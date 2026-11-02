import json
import os
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch, Mock
from editorial.agent import (Blocked, activation_valid, duplicate, evidence_valid,
                             Blogger, slot, official, render, image_for, read, Models, run, news_current)
from editorial.layout_drafts import build
from editorial import apply_draft_corrections


class SafetyTests(unittest.TestCase):
    def test_news_age_boundary_and_missing_provenance(self):
        now = datetime(2026, 11, 2, tzinfo=timezone.utc)
        config = {'source_max_age_days': 5}
        news_current('IA', (now - timedelta(days=5)).isoformat(), config, now)
        for date in [None, 'invalid', (now - timedelta(days=5, seconds=1)).isoformat(),
                     (now + timedelta(seconds=1)).isoformat(), '2026-11-01T00:00:00']:
            with self.assertRaises(Blocked):
                news_current('IA', date, config, now)
        # Historical biographies are not breaking-news announcements.
        news_current('Biografías', None, config, now)

    def test_news_ceiling_cannot_exceed_five_days(self):
        now = datetime(2026, 11, 2, tzinfo=timezone.utc)
        with self.assertRaises(Blocked):
            news_current('Economía', (now - timedelta(days=6)).isoformat(), {'source_max_age_days': 7}, now)

    def test_initial_publish_blocked(self):
        with self.assertRaises(Blocked):
            activation_valid(read('validation.json'))

    def test_publish_stops_before_any_network(self):
        with patch('editorial.agent.SESSION.request') as request, self.assertRaises(Blocked):
            run('publish')
        request.assert_not_called()

    def test_four_layout_canaries_not_articles(self):
        for category, sample in [('IA', 'post-3.html'), ('Economía', 'post-2.html'), ('Tecnología', 'post-1.html'), ('Biografías', 'post-0.html')]:
            content = build(category, sample)
            self.assertIn('BORRADOR DE PRUEBA VISUAL', content)
            self.assertNotIn('{{', content)
            self.assertIn('figcaption', content)
            self.assertIn('No publicar', content)

    def test_publish_needs_runtime_switch(self):
        flags = dict.fromkeys(['approved', 'template_review', 'four_blogger_drafts_reviewed',
                              'duplicate_recovery_test', 'free_tier_account_checked', 'oauth_persistence_checked'], True)
        flags.update(approved_by='owner', draft_ids=['1', '2', '3', '4'])
        with patch.dict(os.environ, {'ENABLE_PUBLISH': 'false'}), self.assertRaises(Blocked):
            activation_valid(flags)

    def test_no_biography_repetition(self):
        self.assertTrue(duplicate('Otra historia', [{'title': 'Tim Berners-Lee: el creador'}], 'Tim Berners Lee'))

    def test_title_near_duplicate(self):
        self.assertTrue(duplicate('La inteligencia artificial cambia las empresas', [{'title': 'La inteligencia artificial cambia las empresas.'}]))

    def test_distinct_slots(self):
        self.assertNotEqual(slot('2026-11-01', 'IA'), slot('2026-11-01', 'Biografías'))
        self.assertEqual(slot('2026-11-01', 'IA'), slot('2026-11-01', 'IA'))

    def test_host_boundary(self):
        config = {'official_domains': ['nist.gov']}
        self.assertTrue(official('https://www.nist.gov/a', config))
        self.assertFalse(official('https://nist.gov.evil.example/a', config))
        with self.assertRaises(Blocked):
            official('http://nist.gov/', config)

    def test_fabricated_evidence(self):
        a = {'title': 'Test', 'lead': 'Lead', 'sections': [{}] * 5,
             'claims': [{'claim': 'test', 'quote': 'a quotation that is not present', 'source_url': 'https://nist.gov/a'}] * 3}
        with self.assertRaises(Blocked):
            evidence_valid(a, [{'url': 'https://nist.gov/a', 'text': 'Other content'}])

    def test_valid_literal_evidence(self):
        a = {'title': 'Test', 'lead': 'Lead', 'sections': [{}] * 5,
             'claims': [{'claim': 'test', 'quote': 'literal evidence from document', 'source_url': 'https://nist.gov/a'}] * 3}
        evidence_valid(a, [{'url': 'https://nist.gov/a', 'text': 'Here is literal evidence from document.'}])

    def test_blogger_insert_always_draft(self):
        blogger = object.__new__(Blogger)
        blogger.request = Mock(return_value={'id': '1', 'status': 'DRAFT'})
        blogger.draft({'title': 'test'}, 'IA', '<p>text</p>', 'abc')
        args = blogger.request.call_args.kwargs
        self.assertEqual(args['params'], {'isDraft': 'true'})
        self.assertIn('mma-slot:abc', args['json']['content'])

    def test_remote_catalog_pagination_all_statuses(self):
        blogger = object.__new__(Blogger)
        blogger.request = Mock(side_effect=[{'items': [{'id': '1'}], 'nextPageToken': 'more'}, {'items': [{'id': '2'}]}])
        self.assertEqual(len(blogger.posts()), 2)
        self.assertIn(('status', 'draft'), blogger.request.call_args.kwargs['params'])
        self.assertIn(('pageToken', 'more'), blogger.request.call_args.kwargs['params'])

    def test_missing_image_blocks(self):
        with self.assertRaises(Blocked):
            image_for('Unknown topic', 'IA')

    def test_paid_account_not_assumed(self):
        with patch.dict(os.environ, {'FREE_TIER_CONFIRMED': 'false'}), self.assertRaises(Blocked):
            Models(read('config.json'), {'calls': {}}).call('test')

    def test_html_injection_escaped_and_related_validated(self):
        a = {'title': 'Test', 'lead': '<script>alert(1)</script>',
             'sections': [{'heading': '<img onerror=x>', 'paragraphs': ['<b>text</b>']}],
             'related_urls': ['https://moneymeets-ai.blogspot.com/a', 'https://moneymeets-ai.blogspot.com/b']}
        image = {'url': 'https://example.org/image.jpg', 'alt': 'portrait', 'author': 'Author',
                 'source_url': 'https://example.org/', 'license_url': 'https://creativecommons.org/licenses/by/4.0/', 'license': 'CC BY 4.0', 'changes': 'Sin cambios'}
        existing = [{'url': u, 'title': 'Existing'} for u in a['related_urls']]
        content = render(a, 'IA', image, [], existing)
        self.assertNotIn('<script>', content)
        self.assertIn('&lt;script&gt;', content)
        self.assertIn('Para seguir entendiendo', content)
        a['related_urls'][0] = 'https://evil.example/'
        with self.assertRaises(Blocked):
            render(a, 'IA', image, [], existing)

    def test_quote_must_exist_in_source(self):
        a = {'title': 'Test', 'lead': 'Lead', 'sections': [{'quote': {'text': 'Inventada', 'source_url': 'https://nist.gov/a'}}] + [{}] * 4,
             'claims': [{'claim': 'test', 'quote': 'literal evidence from document', 'source_url': 'https://nist.gov/a'}] * 3}
        with self.assertRaises(Blocked):
            evidence_valid(a, [{'url': 'https://nist.gov/a', 'text': 'literal evidence from document'}])

    def test_corrections_refuse_live_post_before_any_patch(self):
        values = {'validation.json': {'approved': False}, 'config.json': {},
                  'data/state.json': {'records': [{'id': '1', 'key': 'slot', 'content_sha256': 'old'}]},
                  'data/draft-corrections.json': [{'id': '1', 'bundle': 'data/prepared/test.json'}],
                  'data/prepared/test.json': {'key': 'slot'}}
        blogger = Mock()
        blogger.posts.return_value = [{'id': '1', 'status': 'LIVE'}]
        with patch.object(apply_draft_corrections, 'read', side_effect=lambda name: values[name]), patch.object(apply_draft_corrections, 'Blogger', return_value=blogger), self.assertRaises(Blocked):
            apply_draft_corrections.main()
        blogger.request.assert_not_called()

    def test_profile_update_uses_editorial_local_date(self):
        a = {'title': 'Test', 'lead': 'Test', 'person': 'Person', 'sections': [],
             'facts': [{'label': 'Actualización', 'value': '2 de noviembre de 2026.'}] * 6,
             'related_urls': ['https://moneymeets-ai.blogspot.com/a', 'https://moneymeets-ai.blogspot.com/b']}
        image = {'url': 'https://example.org/i.jpg', 'alt': 'portrait', 'author': 'Author', 'source_url': 'https://example.org/',
                 'license_url': 'https://creativecommons.org/licenses/by/4.0/', 'license': 'CC BY 4.0', 'changes': 'Sin cambios'}
        with patch('editorial.agent.editorial_date', return_value='1 de noviembre de 2026'):
            content = render(a, 'Biografías', image, [], [{'url': u, 'title': 'Existing'} for u in a['related_urls']])
        self.assertIn('1 de noviembre de 2026', content)
        self.assertNotIn('2 de noviembre de 2026', content)


if __name__ == '__main__':
    unittest.main()
