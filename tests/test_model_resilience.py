from datetime import datetime
import os
import unittest
from unittest.mock import Mock, patch
from zoneinfo import ZoneInfo
from editorial import agent


class ModelResilienceTests(unittest.TestCase):
    def call_model(self, replies, cap=3, fallback_model='', groq=False, initial=0, run_limit=None):
        day = datetime.now(ZoneInfo('America/Los_Angeles')).date().isoformat()
        state = {'calls': {day: initial}}
        config = {'max_calls_per_day': cap, 'gemini_model': 'test-model',
                  'fallback_model': fallback_model}
        with patch.dict(os.environ, {'FREE_TIER_CONFIRMED': 'true', 'GEMINI_API_KEY': 'test',
                                    'GROQ_FREE_TIER_CONFIRMED': 'true' if groq else '',
                                    'GROQ_API_KEY': 'test-groq' if groq else '',
                                    'EDITORIAL_DAILY_CALL_LIMIT':
                                        str(run_limit) if run_limit is not None else ''}), \
             patch.object(agent.SESSION, 'post', side_effect=replies) as post, \
             patch.object(agent.time, 'sleep'), patch.object(agent, 'save'):
            try:
                result = agent.Models(config, state).call('test')
            except agent.Blocked as error:
                result = error
        return result, state['calls'][day], post.call_count, post.call_args_list

    def success(self):
        reply = Mock(ok=True, status_code=200)
        reply.json.return_value = {'candidates': [{'finishReason': 'STOP',
            'content': {'parts': [{'text': '{"ok":true}'}]}}]}
        return reply

    def test_production_budget_allows_50_attempts_and_blocks_the_next(self):
        config = agent.read('config.json')
        day = datetime.now(ZoneInfo('America/Los_Angeles')).date().isoformat()
        state = {'calls': {day: 0}}
        with patch.dict(os.environ, {'FREE_TIER_CONFIRMED': 'true', 'GEMINI_API_KEY': 'test'}), \
             patch.object(agent.SESSION, 'post', return_value=self.success()) as post, \
             patch.object(agent.time, 'sleep'), patch.object(agent, 'save'):
            models = agent.Models(config, state)
            for _ in range(config['max_calls_per_day']):
                self.assertEqual(models.call('test'), {'ok': True})
            with self.assertRaises(agent.BudgetExhausted):
                models.call('test')
        self.assertEqual(config['max_calls_per_day'], 50)
        self.assertEqual(state['calls'][day], 50)
        self.assertEqual(post.call_count, 50)

    def test_503_retries_once_and_counts_attempts(self):
        result, used, sent, _ = self.call_model([Mock(ok=False, status_code=503), self.success()])
        self.assertEqual(result, {'ok': True})
        self.assertEqual((used, sent), (2, 2))

    def test_503_uses_confirmed_free_fallback_within_daily_budget(self):
        fallback = Mock(ok=True, status_code=200)
        fallback.json.return_value = {'choices': [{'message': {'content': '{"ok":true}'}}]}
        result, used, sent, requests = self.call_model(
            [Mock(ok=False, status_code=503)] * 3 + [fallback],
            cap=5,
            fallback_model='openai/gpt-oss-20b',
            groq=True,
        )
        self.assertEqual(result, {'ok': True})
        self.assertEqual((used, sent), (4, 4))
        payload = requests[-1].kwargs['json']
        self.assertEqual(payload['max_completion_tokens'], 7000)
        self.assertNotIn('max_tokens', payload)

    def test_failed_groq_fallback_reports_http_status_and_stops(self):
        result, used, sent, _ = self.call_model(
            [Mock(ok=False, status_code=503)] * 3 + [Mock(ok=False, status_code=400)],
            cap=5,
            fallback_model='openai/gpt-oss-20b',
            groq=True,
        )
        self.assertIsInstance(result, agent.ModelUnavailable)
        self.assertIn('HTTP 400', str(result))
        self.assertEqual((used, sent), (4, 4))

    def test_repeated_503_stops_after_three_requests(self):
        result, used, sent, _ = self.call_model([Mock(ok=False, status_code=503)] * 3)
        self.assertIsInstance(result, agent.ModelUnavailable)
        self.assertEqual((used, sent), (3, 3))

    def test_503_cannot_retry_past_budget(self):
        result, used, sent, _ = self.call_model([Mock(ok=False, status_code=503)], cap=1)
        self.assertIsInstance(result, agent.BudgetExhausted)
        self.assertEqual((used, sent), (1, 1))

    def test_zero_budget_sends_nothing(self):
        result, used, sent, _ = self.call_model([], cap=0)
        self.assertIsInstance(result, agent.BudgetExhausted)
        self.assertEqual((used, sent), (0, 0))

    def test_429_is_not_retried(self):
        result, used, sent, _ = self.call_model([Mock(ok=False, status_code=429)])
        self.assertIsInstance(result, agent.ModelUnavailable)
        self.assertEqual((used, sent), (1, 1))

    def test_connection_and_503_share_three_attempt_cap(self):
        import requests
        result, used, sent, _ = self.call_model([requests.ReadTimeout(), Mock(ok=False, status_code=503), Mock(ok=False, status_code=503)])
        self.assertIsInstance(result, agent.ModelUnavailable)
        self.assertEqual((used, sent), (3, 3))

    def test_first_scheduled_run_reserves_calls_for_later_retry(self):
        result, used, sent, _ = self.call_model(
            [self.success()], cap=50, initial=39, run_limit=40)
        self.assertEqual(result, {'ok': True})
        self.assertEqual((used, sent), (40, 1))

        result, used, sent, _ = self.call_model(
            [self.success()], cap=50, initial=40, run_limit=40)
        self.assertIsInstance(result, agent.BudgetExhausted)
        self.assertEqual((used, sent), (40, 0))

    def test_later_scheduled_run_can_use_remaining_daily_calls(self):
        result, used, sent, _ = self.call_model(
            [self.success()], cap=50, initial=40, run_limit=50)
        self.assertEqual(result, {'ok': True})
        self.assertEqual((used, sent), (41, 1))

    def test_failure_report_reads_saved_categories_without_network(self):
        import json
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            day = datetime.now(ZoneInfo('America/Managua')).date().isoformat()
            budget_day = datetime.now(ZoneInfo('America/Los_Angeles')).date().isoformat()
            prepared = root / 'data' / 'prepared' / day
            prepared.mkdir(parents=True)
            (prepared / 'saved.json').write_text(json.dumps({'category': 'IA'}), encoding='utf-8')
            def read(name):
                return ({'timezone': 'America/Managua'} if name == 'config.json'
                        else {'calls': {budget_day: 24}})
            with patch.object(agent, 'ROOT', root), patch.object(agent, 'read', side_effect=read), \
                 patch.object(agent.SESSION, 'post') as post, patch.object(agent.SESSION, 'get') as get:
                result = agent.failure_diagnostics()
            self.assertEqual(result['calls_used'], 24)
            self.assertEqual(result['saved_categories'], ['IA'])
            post.assert_not_called()
            get.assert_not_called()
