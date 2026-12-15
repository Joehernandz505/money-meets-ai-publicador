from copy import deepcopy
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import tempfile
import unittest
from zoneinfo import ZoneInfo
from unittest.mock import Mock, patch

from editorial import agent
from editorial.grounding import (VERSION, GroundingError, bind, catalog,
                                 generation_schema, review_valid, link_catalog, bind_links)

SEO_LEAD = 'x' * 140


class GroundingTests(unittest.TestCase):
    def setUp(self):
        self.sources = [{'url': 'https://research.google/a',
                         'text': 'The trial enrolled 100 adults.\u00a0No children participated. Café e\u0301. ' * 40}]
        self.pointer = next(iter(catalog(self.sources)))
        long_paragraph = ' '.join(f'contexto{index}' for index in range(600))
        self.article = {'title': 'Ensayo con adultos', 'lead': SEO_LEAD, 'person': '',
                        'sections': [{'heading': 'Contexto',
                                      'paragraphs': [long_paragraph if i == 0 else 'Texto.']}
                                     for i in range(5)],
                        'claims': [{'claim': 'Participaron 100 adultos.', 'evidence_id': self.pointer}
                                   for _ in range(3)]}
        self.review = {'approved': True, 'coverage_complete': True, 'title_in_spanish': True, 'issues': [],
                       'claim_checks': [{'claim_index': i, 'supported': True} for i in range(3)]}

    def test_all_source_characters_are_addressable_without_rewriting(self):
        chunks = list(catalog(self.sources).values())
        self.assertEqual(''.join(c['quote'] for c in chunks), self.sources[0]['text'])
        for chunk in chunks:
            self.assertEqual(chunk['quote'], self.sources[0]['text'][chunk['start']:chunk['end']])

    def test_model_never_supplies_literal_evidence(self):
        bind(self.article, self.sources)
        agent.evidence_valid(self.article, self.sources)
        self.assertEqual(self.article['claims'][0]['quote'], catalog(self.sources)[self.pointer]['quote'])

    def test_unknown_and_other_document_pointers_fail(self):
        for pointer in ['made-up', self.pointer.replace('e-', 'forged-', 1)]:
            self.article['claims'][0]['evidence_id'] = pointer
            with self.assertRaises(GroundingError):
                bind(self.article, self.sources)
        other = [{'url': 'https://research.google/b', 'text': self.sources[0]['text']}]
        self.assertNotIn(self.pointer, catalog(other))

    def test_no_fuzzy_repair_of_translated_or_changed_quote(self):
        bind(self.article, self.sources)
        self.article['claims'][0]['quote'] = 'El estudio incluyó a cien adultos.'
        with self.assertRaises(GroundingError):
            bind(self.article, self.sources)

    def test_changed_source_invalidates_old_pointer(self):
        self.sources[0]['text'] = self.sources[0]['text'].replace('100', '900')
        with self.assertRaises(GroundingError):
            bind(self.article, self.sources)

    def test_generation_schema_constrains_pointer_and_does_not_mutate_base(self):
        base = agent.read('editorial/article-schema.json')
        before = deepcopy(base)
        schema = generation_schema(base, catalog(self.sources))
        article_schema, blocked = schema['properties']['result']['anyOf']
        claims = article_schema['properties']['claims']['items']
        self.assertEqual(article_schema['properties']['sections']['minItems'], 5)
        self.assertEqual(article_schema['properties']['sections']['maxItems'], 6)
        self.assertEqual(blocked['required'], ['blocked'])
        self.assertEqual(claims['required'], ['claim', 'evidence_id'])
        self.assertEqual(claims['properties']['evidence_id']['enum'], list(catalog(self.sources)))
        self.assertEqual(base, before)

    def test_wrapped_article_is_extracted_and_saved_as_unvalidated(self):
        models = Mock()
        models.call.return_value = {'result': self.article}
        with patch.object(agent, 'save') as save:
            result = agent.generate_article(models, 'prompt', {}, 'proposal.json', {}, 'IA')
        self.assertEqual(result, self.article)
        self.assertEqual(save.call_args.args[1]['status'], 'unvalidated')

    def test_related_links_can_only_come_from_the_existing_catalog(self):
        urls = ['https://moneymeets-ai.blogspot.com/a', 'https://moneymeets-ai.blogspot.com/b', '']
        schema = generation_schema(agent.read('editorial/article-schema.json'), catalog(self.sources), urls)
        article = schema['properties']['result']['anyOf'][0]
        self.assertEqual(article['properties']['related_urls']['items']['enum'], ['r0', 'r1'])
        links = link_catalog(urls)
        sample = {'related_urls': ['r1', 'r0']}
        bind_links(sample, links)
        self.assertEqual(sample['related_urls'], [urls[1], urls[0]])
        with self.assertRaises(GroundingError):
            bind_links({'related_urls': ['r1', 'invented']}, links)
        with self.assertRaises(GroundingError):
            generation_schema(agent.read('editorial/article-schema.json'), catalog(self.sources), urls[:1])

    def test_image_search_broadens_after_unusable_results_not_only_empty_results(self):
        rejected = Mock()
        rejected.json.return_value = {'query': {'pages': {'1': {'imageinfo': [
            {'extmetadata': {'LicenseShortName': {'value': 'All rights reserved'}}}]}}}}
        accepted = Mock()
        accepted.json.return_value = {'query': {'pages': {'2': {'title': 'File:Laptop.jpg', 'imageinfo': [{
            'url': 'https://upload.wikimedia.org/laptop.jpg',
            'descriptionurl': 'https://commons.wikimedia.org/wiki/File:Laptop.jpg',
            'extmetadata': {k: {'value': v} for k, v in {
                'LicenseShortName': 'CC BY 4.0', 'Artist': 'Photographer',
                'LicenseUrl': 'https://creativecommons.org/licenses/by/4.0/',
                'ImageDescription': 'Laptop'}.items()}}]}}}}
        photo = Mock(ok=True, content=b'photo', headers={'Content-Type': 'image/jpeg'})
        models = Mock()
        models.call.return_value = {'clean': True, 'relevant': True, 'alt': 'Portátil'}
        with patch.object(agent.SESSION, 'get', side_effect=[rejected, accepted, photo]) as get:
            result = agent.commons_image('laptop coding desk', 'Herramientas de IA', models)
        self.assertEqual(get.call_args_list[1].kwargs['params']['gsrsearch'], 'laptop filetype:bitmap')
        self.assertEqual(result['url'], 'https://upload.wikimedia.org/laptop.jpg')
        self.assertEqual(models.call.call_count, 1)

    def test_rejected_chart_query_becomes_a_photograph_query(self):
        self.assertEqual(agent.photo_query('banking data charts', 'Economía'), 'bank building')
        self.assertEqual(agent.photo_query('server rack code editor', 'IA'), 'computer laboratory')
        self.assertEqual(agent.photo_query('server rack network cables', 'Tecnología'), 'server rack network cables')
        self.assertEqual(agent.photo_query('Donald Knuth', 'Biografías'), 'Donald Knuth')
        self.assertEqual(agent.photo_query('banking data charts', 'Economía', 'ECB publishes banking data'),
                         'European Central Bank Frankfurt')

    def test_curated_institution_photo_requires_matching_source_and_is_not_reused(self):
        image = next(i for i in agent.read('data/images.json') if i.get('source_hosts') == ['ecb.europa.eu'])
        with patch.object(agent, 'read', side_effect=lambda name: [image] if name == 'data/images.json' else {'records': []}):
            self.assertEqual(agent.image_for('A new ECB release', 'Economía', ['https://www.ecb.europa.eu/press/a'])['url'], image['url'])
            with self.assertRaises(agent.Blocked):
                agent.image_for('Other institution', 'Economía', ['https://www.federalreserve.gov/a'])
        with patch.object(agent, 'read', side_effect=lambda name: [image] if name == 'data/images.json'
                          else {'records': [{'image': {'url': image['url']}}]}):
            with self.assertRaises(agent.Blocked):
                agent.image_for('Another ECB release', 'Economía', ['https://www.ecb.europa.eu/press/b'])

    def test_structured_refusal_cannot_become_a_fake_article(self):
        models = Mock()
        models.call.return_value = {'result': {'blocked': 'No evidence'}}
        with patch.object(agent, 'save'):
            result = agent.generate_article(models, 'prompt', {}, 'proposal.json', {}, 'IA')
        with self.assertRaises(agent.Blocked):
            agent.evidence_valid(result, self.sources)

    def test_api_contract_failure_does_not_retry_another_topic(self):
        blogger = Mock(refresh_token_expires_in=None)
        blogger.posts.return_value = []
        read = agent.read
        with patch.object(agent.Path, 'exists', return_value=False), \
             patch.object(agent, 'read', side_effect=lambda name: dict(read(name), allow_partial_batch=False) if name == 'config.json' else read(name)), \
             patch.object(agent, 'activation_valid'), \
             patch.object(agent, 'Blogger', return_value=blogger), \
             patch.object(agent, 'verified_topic', side_effect=agent.ModelUnavailable('HTTP 400')) as topics:
            with self.assertRaises(agent.ModelUnavailable):
                agent.run('publish')
        self.assertEqual(topics.call_count, 1)
        blogger.draft.assert_not_called()

    def test_temporary_validation_allowance_has_a_hard_ceiling(self):
        day = datetime.now(ZoneInfo('America/Los_Angeles')).date().isoformat()
        config = dict(agent.read('config.json'), max_calls_per_day=32, _validation_extra_calls=8)
        reply = Mock(ok=True)
        reply.json.return_value = {'candidates': [{'finishReason': 'STOP',
            'content': {'parts': [{'text': '{"ok":true}'}]}}]}
        with patch.dict(os.environ, {'FREE_TIER_CONFIRMED': 'true', 'GEMINI_API_KEY': 'unit-test'}), \
             patch.object(agent.SESSION, 'post', return_value=reply) as post, \
             patch.object(agent.time, 'sleep'), patch.object(agent, 'save'):
            state = {'calls': {day: 32}}
            self.assertEqual(agent.Models(config, state).call('test'), {'ok': True})
            self.assertEqual(state['calls'][day], 33)
            with self.assertRaises(agent.Blocked):
                agent.Models(config, {'calls': {day: 40}}).call('test')
            self.assertEqual(post.call_count, 1)

    def test_timed_out_model_request_retries_once_and_counts_both_attempts(self):
        import requests
        day = datetime.now(ZoneInfo('America/Los_Angeles')).date().isoformat()
        config = dict(agent.read('config.json'), max_calls_per_day=3)
        reply = Mock(ok=True)
        reply.json.return_value = {'candidates': [{'finishReason': 'STOP',
            'content': {'parts': [{'text': '{"ok":true}'}]}}]}
        with patch.dict(os.environ, {'FREE_TIER_CONFIRMED': 'true', 'GEMINI_API_KEY': 'unit-test'}), \
             patch.object(agent.SESSION, 'post', side_effect=[requests.ReadTimeout(), reply]) as post, \
             patch.object(agent.time, 'sleep'), patch.object(agent, 'save'):
            state = {'calls': {day: 0}}
            self.assertEqual(agent.Models(config, state).call('test'), {'ok': True})
            self.assertEqual(state['calls'][day], 2)
            self.assertEqual(post.call_count, 2)

    def test_literal_quote_is_not_semantic_approval(self):
        # A real quote about adults cannot automatically support a claim about children.
        self.article['claims'][0]['claim'] = 'Participaron 100 niños.'
        bind(self.article, self.sources)
        agent.evidence_valid(self.article, self.sources)
        self.review['claim_checks'][0]['supported'] = False
        self.assertFalse(review_valid(self.review, self.article))

    def test_review_must_cover_every_claim_once_and_every_published_fact(self):
        self.assertTrue(review_valid(self.review, self.article))
        variants = []
        for field, value in [('coverage_complete', False), ('issues', ['Fecha ausente']), ('claim_checks', [])]:
            review = deepcopy(self.review)
            review[field] = value
            variants.append(review)
        review = deepcopy(self.review)
        review['claim_checks'][1]['claim_index'] = 0
        variants.append(review)
        review = deepcopy(self.review)
        review['claim_checks'][0]['claim_index'] = False
        variants.append(review)
        for review in variants:
            self.assertFalse(review_valid(review, self.article))

    def test_feed_downloads_are_not_repeated_for_candidate_retries(self):
        from email.utils import format_datetime
        config = {'feeds': {'IA': ['https://research.google/feed']}, 'official_domains': ['research.google'],
                  'source_max_age_days': 5}
        date = format_datetime(datetime.now(timezone.utc))
        feed = ('<rss><channel><item><title>Research finding</title><link>https://research.google/new</link>'
                '<pubDate>' + date + '</pubDate></item></channel></rss>').encode()
        with patch.object(agent, 'get_official', return_value=Mock(content=feed)) as get:
            agent.discover('IA', config, [])
            agent.discover('IA', config, [])
        self.assertEqual(get.call_count, 1)

    def test_original_day_precision_does_not_invent_an_hour(self):
        now = datetime(2026, 11, 7, 18, tzinfo=timezone.utc)
        agent.news_date_valid('Herramientas de IA', '2026-11-03', {'source_max_age_days': 5}, now)
        agent.news_date_valid('Herramientas de IA', '2026-11-02', {'source_max_age_days': 5}, now)
        for date in ['2026-11-08']:
            with self.assertRaises(agent.Blocked):
                agent.news_date_valid('Herramientas de IA', date, {'source_max_age_days': 5}, now)

    def test_discover_falls_back_to_the_newest_unused_historical_topic(self):
        from email.utils import format_datetime
        now = datetime.now(timezone.utc)
        older = format_datetime(now - timedelta(days=45))
        newer = format_datetime(now - timedelta(days=20))
        feed = ('<rss><channel>'
            '<item><title>Historical research update</title><link>https://research.google/older</link><pubDate>' + older + '</pubDate></item>'
            '<item><title>Earlier AI announcement</title><link>https://research.google/newer</link><pubDate>' + newer + '</pubDate></item>'
            '</channel></rss>').encode()
        config = {'feeds': {'IA': ['https://research.google/feed']},
                  'official_domains': ['research.google'], 'source_max_age_days': 5}
        with patch.object(agent, 'get_official', return_value=Mock(content=feed)), \
             patch.object(agent, 'read', side_effect=lambda name: {'records': []} if name == 'data/state.json' else {}):
            topic = agent.discover('IA', config, [])
        self.assertEqual(topic['sources'], ['https://research.google/newer'])
        self.assertTrue(agent.historical_source(topic['date'], config))

    def test_verified_topic_adds_matching_source_from_an_independent_publisher(self):
        date = datetime.now(timezone.utc).isoformat()
        primary = {'title': 'Gemini Enterprise agents access', 'sources': ['https://blog.google/primary'],
                   'date': date}
        candidates = [
            primary,
            {'title': 'Securing access to Gemini Enterprise agents', 'sources': ['https://openai.com/related'],
             'date': date},
            {'title': 'Gemini Enterprise agents access explained', 'sources': ['https://research.google/same-publisher'],
             'date': date},
            {'title': 'Gemini weather forecasting', 'sources': ['https://openai.com/unrelated'], 'date': date},
        ]
        config = {'official_domains': ['blog.google', 'openai.com', 'research.google'],
                  'publisher_groups': {'google': ['blog.google', 'research.google']},
                  '_topic_candidates': {'IA': candidates}}
        source_results = {
            'https://blog.google/primary': {'url': 'https://blog.google/primary'},
            'https://openai.com/related': {'url': 'https://openai.com/related'},
            'https://research.google/same-publisher': {'url': 'https://research.google/same-publisher'},
        }
        with patch.object(agent, 'read', return_value={'records': []}), \
             patch.object(agent, 'discover', return_value=primary), \
             patch.object(agent, 'source', side_effect=lambda url, _config: source_results[url]) as fetch:
            topic, sources = agent.verified_topic('IA', config, [])
        self.assertEqual(topic, primary)
        self.assertEqual([item['url'] for item in sources],
                         ['https://blog.google/primary', 'https://openai.com/related'])
        self.assertEqual(fetch.call_count, 2)

    def test_verified_biography_does_not_require_a_news_date(self):
        topic = {'title': 'New computer scientist', 'person': 'New computer scientist',
                 'sources': ['https://mathshistory.st-andrews.ac.uk/Biographies/New/']}
        source = {'url': topic['sources'][0], 'title': 'Biography', 'text': 'Verified profile'}
        config = {'official_domains': ['mathshistory.st-andrews.ac.uk'], 'publisher_groups': {}}
        with patch.object(agent, 'read', return_value={'records': []}), \
             patch.object(agent, 'discover', return_value=topic), \
             patch.object(agent, 'source', return_value=source):
            verified, sources = agent.verified_topic('Biografías', config, [])
        self.assertEqual(verified, topic)
        self.assertEqual(sources, [source])

    def test_modification_date_never_replaces_original_publication(self):
        from bs4 import BeautifulSoup
        soup = BeautifulSoup('<script type="application/ld+json">'
            '{"@type":"Article","datePublished":"2026-11-03","dateModified":"2026-11-07"}'
            '</script>', 'html.parser')
        self.assertEqual(agent.publication_date(soup), '2026-11-03')
        soup = BeautifulSoup('<script type="application/ld+json">'
            '{"@type":"Article","dateModified":"2026-11-07"}</script>', 'html.parser')
        self.assertIsNone(agent.publication_date(soup))

    def test_undated_official_feed_uses_article_original_date(self):
        config = {'feeds': {'Herramientas de IA': ['https://research.google/feed']},
                  'official_domains': ['research.google'], 'source_max_age_days': 5,
                  'tool_announcement_terms': ['gemini']}
        feed = b'<rss><channel><item><title>Gemini routing</title><link>https://research.google/new</link></item></channel></rss>'
        original = datetime.now(timezone.utc).date().isoformat()
        with patch.object(agent, 'get_official', return_value=Mock(content=feed)), \
             patch.object(agent, 'source', return_value={'published_at': original}):
            topic = agent.discover('Herramientas de IA', config, [])
        self.assertEqual(topic['date'], original)

    def test_403_skips_denied_host_without_repeated_requests(self):
        import requests
        now = datetime.now(timezone.utc).isoformat()
        topics = [{'title': str(i), 'sources': [url], 'date': now} for i, url in enumerate(
            ['https://openai.com/a', 'https://openai.com/b', 'https://research.google/c'])]
        response = requests.Response()
        response.status_code, response.url = 403, topics[0]['sources'][0]
        error = requests.HTTPError(response=response)
        with patch.object(agent, 'discover', side_effect=topics), \
             patch.object(agent, 'source', side_effect=[error, self.sources[0]]) as get:
            topic, _ = agent.verified_topic('IA', {'source_max_age_days': 5}, [])
        self.assertEqual(topic['sources'], ['https://research.google/c'])
        self.assertEqual(get.call_count, 2)

    def test_redirected_duplicate_is_rejected_before_generation(self):
        now = datetime.now(timezone.utc).isoformat()
        topics = [{'title': 'Redirect', 'sources': ['https://deepmind.google/new'], 'date': now},
                  {'title': 'Distinct', 'sources': ['https://research.google/distinct'], 'date': now}]
        existing = [{'title': 'Unrelated headline', 'source_urls': ['https://blog.google/used/']}]
        with patch.object(agent, 'discover', side_effect=topics), \
             patch.object(agent, 'source', side_effect=[{'url': 'https://blog.google/used/?utm_source=test'},
                                                       {'url': 'https://research.google/distinct'}]):
            topic, _ = agent.verified_topic('Herramientas de IA', {'source_max_age_days': 5}, existing)
        self.assertEqual(topic['title'], 'Distinct')

    def test_checkpoints_reject_tampering_stale_sources_and_changed_policy(self):
        config = agent.read('config.json')
        bind(self.article, self.sources)
        src = self.sources[0]
        src.update(sha256=hashlib.sha256(src['text'].encode()).hexdigest(),
                   retrieved_at=datetime.now(timezone.utc).isoformat())
        item = {'key': 'test', 'category': 'IA', 'pipeline_version': VERSION,
                'policy_sha256': agent.policy_fingerprint(config, 'IA'), 'sources': self.sources,
                'article': self.article, 'review': self.review,
                'news_published_at': datetime.now(timezone.utc).isoformat()}
        item['validation_sha256'] = agent.bundle_fingerprint(item)
        self.assertTrue(agent.reusable_bundle(item, 'test', 'IA', config, []))
        changed = deepcopy(item)
        changed['article']['title'] = 'Changed after review'
        self.assertFalse(agent.reusable_bundle(changed, 'test', 'IA', config, []))
        changed = deepcopy(item)
        changed['sources'][0]['retrieved_at'] = (datetime.now(timezone.utc) - timedelta(days=2)).isoformat()
        changed['validation_sha256'] = agent.bundle_fingerprint(changed)
        self.assertFalse(agent.reusable_bundle(changed, 'test', 'IA', config, []))
        changed_config = dict(config, gemini_model='different-model')
        self.assertFalse(agent.reusable_bundle(item, 'test', 'IA', changed_config, []))

    def test_publish_mode_recovers_checkpoint_before_failed_later_category(self):
        import shutil
        bind(self.article, self.sources)
        self.article['related_urls'] = [x['url'] for x in agent.read('data/existing.json')[:2]]
        src = self.sources[0]
        src.update(title='Official', sha256=hashlib.sha256(src['text'].encode()).hexdigest(),
                   retrieved_at=datetime.now(timezone.utc).isoformat())
        image = {'url': 'https://example.org/i.jpg', 'alt': 'Photo', 'author': 'Author',
                 'source_url': 'https://example.org/', 'license_url': 'https://creativecommons.org/licenses/by/4.0/',
                 'license': 'CC BY 4.0', 'changes': 'Sin cambios', 'reviewed_by': 'test', 'reviewed_at': 'now'}
        blogger = Mock(refresh_token_expires_in=None)
        blogger.posts.return_value = []
        topic = {'title': 'Research adults', 'sources': [src['url']],
                 'date': datetime.now(timezone.utc).isoformat()}
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ('templates', 'evidence', 'data', 'editorial'):
                shutil.copytree(agent.ROOT / name, root / name,
                                ignore=shutil.ignore_patterns('prepared', 'proposals', '__pycache__'))
            previous = len(list((root / 'data/prepared').glob('*/*.json')))
            config = dict(agent.read('config.json'), allow_partial_batch=False)
            (root / 'config.json').write_text(json.dumps(config), encoding='utf-8')
            shutil.copy(agent.ROOT / 'validation.json', root / 'validation.json')
            with patch.object(agent, 'ROOT', root), patch.object(agent, 'activation_valid'), \
                 patch.object(agent, 'Blogger', return_value=blogger), \
                 patch.object(agent, 'verified_topic', side_effect=[(topic, self.sources), agent.Blocked('No source'), agent.Blocked('No source')]), \
                 patch.object(agent, 'image_for', return_value=image), \
                 patch.object(agent.Models, 'call', side_effect=[self.article, self.review]) as model:
                with self.assertRaises(agent.Blocked):
                    agent.run('publish')
                self.assertEqual(model.call_count, 2)
                self.assertEqual(len(list((root / 'data/prepared').glob('*/*.json'))), previous + 1)
                blogger.draft.assert_not_called()
                blogger.publish.assert_not_called()
            # A second attempt must reuse IA and fail on the next category with
            # zero generation calls and zero remote mutations.
            with patch.object(agent, 'ROOT', root), patch.object(agent, 'activation_valid'), \
                 patch.object(agent, 'Blogger', return_value=blogger), \
                 patch.object(agent, 'verified_topic', side_effect=agent.Blocked('No source')) as discover, \
                 patch.object(agent.Models, 'call') as model:
                with self.assertRaises(agent.Blocked):
                    agent.run('publish')
                self.assertEqual(discover.call_args.args[0], 'Herramientas de IA')
                model.assert_not_called()
                blogger.draft.assert_not_called()
                blogger.publish.assert_not_called()


if __name__ == '__main__':
    unittest.main()
