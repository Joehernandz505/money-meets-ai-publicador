import os
import unittest
from unittest.mock import Mock, patch

from editorial import groq_smoke


class GroqSmokeTests(unittest.TestCase):
    def test_smoke_allows_reasoning_tokens_and_checks_json_response(self):
        catalog = Mock(ok=True)
        catalog.json.return_value = {'data': [{'id': 'openai/gpt-oss-20b'}]}
        completion = Mock(ok=True)
        completion.json.return_value = {
            'choices': [{'message': {'content': '{"ok": true}'}}]}
        with patch.dict(os.environ, {'GROQ_FREE_TIER_CONFIRMED': 'true',
                                     'GROQ_API_KEY': 'test-key'}), \
             patch.object(groq_smoke, 'read', return_value={
                 'fallback_model': 'openai/gpt-oss-20b'}), \
             patch.object(groq_smoke.requests, 'get', return_value=catalog), \
             patch.object(groq_smoke.requests, 'post', return_value=completion) as post:
            groq_smoke.main()
        payload = post.call_args.kwargs['json']
        self.assertEqual(payload['max_completion_tokens'], 512)
        self.assertEqual(payload['temperature'], 0)
        self.assertEqual(payload['response_format'], {'type': 'json_object'})

    def test_smoke_rejects_non_json_completion(self):
        catalog = Mock(ok=True)
        catalog.json.return_value = {'data': [{'id': 'openai/gpt-oss-20b'}]}
        completion = Mock(ok=True)
        completion.json.return_value = {
            'choices': [{'message': {'content': 'not json'}}]}
        with patch.dict(os.environ, {'GROQ_FREE_TIER_CONFIRMED': 'true',
                                     'GROQ_API_KEY': 'test-key'}), \
             patch.object(groq_smoke, 'read', return_value={
                 'fallback_model': 'openai/gpt-oss-20b'}), \
             patch.object(groq_smoke.requests, 'get', return_value=catalog), \
             patch.object(groq_smoke.requests, 'post', return_value=completion), \
             self.assertRaises(SystemExit):
            groq_smoke.main()


if __name__ == '__main__':
    unittest.main()
