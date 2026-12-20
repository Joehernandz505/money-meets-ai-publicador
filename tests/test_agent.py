import json
import os
import unittest
import shutil
import tempfile
from pathlib import Path
from datetime import datetime, timedelta, timezone
from unittest.mock import patch, Mock
from editorial import agent
from editorial.agent import (Blocked, activation_valid, duplicate, evidence_valid,
                             Blogger, slot, official, render, image_for, read, Models, run, news_date_valid,
                             CATEGORIES, source_identity, discover, verified_topic, commons_image, resolve_source_references,
                             historical_source, article_word_count, require_article_length, MIN_ARTICLE_WORDS, ROOT,
                             select_image)
from editorial.grounding import catalog as evidence_catalog
from editorial.layout_drafts import build
from editorial import apply_draft_corrections


class SafetyTests(unittest.TestCase):
    def test_news_requires_a_verified_past_date_but_allows_history(self):
        now = datetime(2026, 11, 2, tzinfo=timezone.utc)
        config = {'source_max_age_days': 5}
        news_date_valid('IA', (now - timedelta(days=5)).isoformat(), config, now)
        news_date_valid('IA', (now - timedelta(days=365)).isoformat(), config, now)
        for date in [None, 'invalid', (now + timedelta(seconds=1)).isoformat(), '2026-11-03T00:00:00']:
            with self.assertRaises(Blocked):
                news_date_valid('IA', date, config, now)
        # Historical biographies are not breaking-news announcements.
        news_date_valid('Biografías', None, config, now)

    def test_old_news_is_allowed_with_a_verified_original_date(self):
        now = datetime(2026, 11, 2, tzinfo=timezone.utc)
        old_date = (now - timedelta(days=90)).isoformat()
        news_date_valid('Economía', old_date, {'source_max_age_days': 7}, now)
        self.assertTrue(historical_source(old_date, {'source_max_age_days': 5}, now))
        self.assertFalse(historical_source((now - timedelta(days=1)).isoformat(),
                                           {'source_max_age_days': 5}, now))

    def test_published_article_minimum_doubles_archived_shortest(self):
        article = {'lead': 'palabra ' * (MIN_ARTICLE_WORDS - 1)}
        self.assertEqual(article_word_count(article), MIN_ARTICLE_WORDS - 1)
        with self.assertRaisesRegex(Blocked, f'mínimo {MIN_ARTICLE_WORDS}'):
            require_article_length(article)
        article['lead'] += 'palabra'
        require_article_length(article)

    def test_initial_publish_blocked(self):
        with self.assertRaises(Blocked):
            activation_valid({'approved': False})

    def test_publish_stops_before_any_network(self):
        with patch.dict(os.environ, {'ENABLE_PUBLISH': 'false'}), patch('editorial.agent.SESSION.request') as request, self.assertRaises(Blocked):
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
        flags = dict.fromkeys(['approved', 'template_review', 'five_blogger_drafts_reviewed',
                              'duplicate_recovery_test', 'free_tier_account_checked', 'oauth_persistence_checked'], True)
        flags.update(approved_by='owner', draft_ids=['1', '2', '3', '4', '5'], validated_categories=CATEGORIES)
        with patch.dict(os.environ, {'ENABLE_PUBLISH': 'false'}), self.assertRaises(Blocked):
            activation_valid(flags)

    def test_old_four_article_approval_cannot_activate_five(self):
        flags = dict.fromkeys(['approved', 'template_review', 'four_blogger_drafts_reviewed',
                              'duplicate_recovery_test', 'free_tier_account_checked', 'oauth_persistence_checked'], True)
        flags.update(approved_by='owner', draft_ids=['1', '2', '3', '4'])
        with patch.dict(os.environ, {'ENABLE_PUBLISH': 'true'}), self.assertRaises(Blocked):
            activation_valid(flags)

    def test_five_article_approval_requires_distinct_ids_and_categories(self):
        flags = dict.fromkeys(['approved', 'template_review', 'five_blogger_drafts_reviewed',
                              'duplicate_recovery_test', 'free_tier_account_checked', 'oauth_persistence_checked'], True)
        flags.update(approved_by='owner', draft_ids=['1', '2', '3', '4', '5'], validated_categories=CATEGORIES)
        with patch.dict(os.environ, {'ENABLE_PUBLISH': 'true'}):
            activation_valid(flags)
            flags['draft_ids'][-1] = '1'
            with self.assertRaises(Blocked):
                activation_valid(flags)

    def test_tools_uses_same_template_as_ia(self):
        self.assertEqual((ROOT / 'templates/Herramientas de IA.html').read_bytes(),
                         (ROOT / 'templates/IA.html').read_bytes())

    def test_source_reuse_blocks_tracking_variants(self):
        self.assertEqual(source_identity('https://www.ecb.europa.eu//press/a/?utm_source=test'),
                         source_identity('https://www.ecb.europa.eu/press/a'))

    def test_empty_image_search_uses_one_broader_query_without_generation(self):
        response = Mock()
        response.json.return_value = {}
        models = Mock()
        with patch('editorial.agent.SESSION.get', return_value=response) as request, self.assertRaises(Blocked):
            commons_image('smartwatch sensor heart pulse', 'IA', models)
        self.assertEqual(request.call_count, 2)
        self.assertEqual(request.call_args.kwargs['params']['gsrsearch'], 'smartwatch filetype:bitmap')
        self.assertEqual(request.call_args_list[0].kwargs['params']['gsrlimit'], 8)
        self.assertEqual(request.call_args_list[1].kwargs['params']['gsrlimit'], 20)
        models.call.assert_not_called()

    def test_tools_image_search_tries_generic_laptop_without_bypassing_review(self):
        models = Mock()
        with patch('editorial.agent.image_for', side_effect=Blocked('No curated image')), \
             patch('editorial.agent.read', return_value={'commons_discovery_enabled': True}), \
             patch('editorial.agent.commons_image',
                   side_effect=[Blocked('No relevant image'), {'url': 'https://commons.example/laptop.jpg'}]) as search:
            result = select_image(
                'A tool announcement', 'Herramientas de IA',
                {'image_query': 'coding desk with laptop'}, [], models, set())
        self.assertEqual(result['url'], 'https://commons.example/laptop.jpg')
        self.assertEqual(search.call_args_list[1].args[0], 'laptop computer')

    def test_zero_publication_alert_is_visible_and_includes_category_reasons(self):
        import json
        import tempfile
        from contextlib import redirect_stdout
        from io import StringIO

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'run').mkdir()
            result_path = root / 'run' / 'result.json'
            summary_path = root / 'summary.md'
            result_path.write_text(json.dumps({
                'mode': 'publish', 'published': 0,
                'incomplete': {'IA': 'No hubo imagen licenciada'},
            }), encoding='utf-8')
            output = StringIO()
            with patch.object(agent, 'ROOT', root), \
                 patch.dict(os.environ, {'GITHUB_STEP_SUMMARY': str(summary_path)}), \
                 redirect_stdout(output), self.assertRaises(SystemExit) as raised:
                agent.alert_no_publication('publish')
            self.assertEqual(raised.exception.code, 1)
            self.assertIn('::error title=Sin publicaciones::', output.getvalue())
            self.assertIn('0 artículos publicados', summary_path.read_text(encoding='utf-8'))
            self.assertIn('IA', summary_path.read_text(encoding='utf-8'))

    def test_zero_publication_alert_ignores_partial_success_and_non_publish_modes(self):
        import json
        import tempfile
        from contextlib import redirect_stdout
        from io import StringIO

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'run').mkdir()
            (root / 'run' / 'result.json').write_text(
                json.dumps({'mode': 'publish', 'published': 2}), encoding='utf-8')
            summary_path = root / 'summary.md'
            with patch.object(agent, 'ROOT', root), \
                 patch.dict(os.environ, {'GITHUB_STEP_SUMMARY': str(summary_path)}), \
                 redirect_stdout(StringIO()) as output:
                agent.alert_no_publication('publish')
                agent.alert_no_publication('draft')
            self.assertEqual(output.getvalue(), '')
            self.assertFalse(summary_path.exists())

    def test_commons_returns_the_image_url_actually_verified(self):
        metadata = {k: {'value': v} for k, v in {'LicenseShortName': 'CC BY 4.0', 'Artist': 'Author',
                    'LicenseUrl': 'https://creativecommons.org/licenses/by/4.0/', 'ImageDescription': 'Server'}.items()}
        info = {'url': 'https://upload.wikimedia.org/original.jpg', 'thumburl': 'https://thumb.wikimedia.org/verified.jpg',
                'descriptionurl': 'https://commons.wikimedia.org/wiki/File:Server.jpg', 'extmetadata': metadata}
        api = Mock()
        api.json.return_value = {'query': {'pages': {'1': {'title': 'File:Server.jpg', 'imageinfo': [info]}}}}
        photo = Mock(ok=True, content=b'image', headers={'Content-Type': 'image/jpeg'})
        models = Mock()
        models.call.return_value = {'clean': True, 'relevant': True, 'alt': 'Servidor'}
        with patch('editorial.agent.SESSION.get', side_effect=[api, photo]):
            result = commons_image('server', 'IA', models)
        self.assertEqual(result['url'], info['thumburl'])

    def test_tools_selects_unused_announcements_not_research(self):
        config = read('config.json')
        from email.utils import format_datetime
        date = format_datetime(datetime.now(timezone.utc) - timedelta(hours=1))
        feed = '<rss><channel>' + ''.join('<item><title>' + title + '</title><link>https://openai.com/' + path + '</link><pubDate>' + date + '</pubDate></item>'
            for title, path in [('New ChatGPT app', 'used'), ('Memory research', 'research'), ('Codex new features', 'new')]) + '</channel></rss>'
        with patch('editorial.agent.get_official', return_value=Mock(content=feed.encode())):
            topic = discover('Herramientas de IA', config, [{'title': 'Unrelated', 'source_urls': ['https://openai.com/used/?utm_source=x']}])
        self.assertEqual(topic['sources'], ['https://openai.com/new'])

    def test_unavailable_source_tries_next_topic_without_generation(self):
        from requests import HTTPError
        topics = [{'title': 'Unavailable tool', 'sources': ['https://openai.com/a'], 'date': datetime.now(timezone.utc).isoformat()},
                  {'title': 'Accessible tool', 'sources': ['https://openai.com/b'], 'date': datetime.now(timezone.utc).isoformat()}]
        with patch('editorial.agent.discover', side_effect=topics) as discovery, \
             patch('editorial.agent.source', side_effect=[HTTPError(), {'url': 'https://openai.com/b'}]):
            topic, sources = verified_topic('Herramientas de IA', read('config.json'), [])
        self.assertEqual(topic['title'], 'Accessible tool')
        self.assertEqual(discovery.call_args.args[2][0]['source_urls'], ['https://openai.com/a'])

    def test_new_five_article_batch_recovery_never_republishes_old_posts(self):
        from editorial import agent
        titles = ['La memoria de las máquinas', 'Codex transforma el trabajo diario',
                  'Comunicaciones cuánticas seguras', 'Grace Hopper y su legado', 'Inflación y decisiones monetarias']
        old = [{'id': 'old-live', 'title': 'Katherine Johnson: matemáticas espaciales', 'status': 'LIVE', 'content': '<!-- mma-slot:old -->'},
               {'id': 'old-draft', 'title': 'Antigua noticia NIST', 'status': 'DRAFT', 'content': '<!-- mma-slot:older -->'}]
        posts = list(old)
        blogger = Mock()
        blogger.refresh_token_expires_in = None
        blogger.posts.side_effect = lambda: list(posts)
        def insert(article, category, content, key):
            post = {'id': str(len(posts) + 1), 'title': article['title'], 'status': 'DRAFT',
                    'content': content + '<!-- mma-slot:' + key + ' -->'}
            posts.append(post)
            return post
        blogger.draft.side_effect = insert
        text = 'literal evidence from the official primary source'
        long_text = ' '.join(['análisis'] * 600)
        image = {'url': 'https://example.org/i.jpg', 'alt': 'Photo', 'author': 'Author', 'source_url': 'https://example.org/',
                 'license_url': 'https://creativecommons.org/licenses/by/4.0/', 'license': 'CC BY 4.0', 'changes': 'Sin cambios',
                 'reviewed_by': 'test', 'reviewed_at': '2026-11-05'}
        catalog = [{'title': 'Other', 'url': 'https://moneymeets-ai.blogspot.com/a'}, {'title': 'Another', 'url': 'https://moneymeets-ai.blogspot.com/b'}]
        replies = []
        for i, category in enumerate(CATEGORIES):
            url = 'https://openai.com/source-' + str(i)
            article = {'title': titles[i], 'lead': 'Lead', 'person': 'Grace Hopper' if category == 'Biografías' else '',
                       'sections': [{'heading': 'Section', 'paragraphs': [long_text if j == 0 else 'Paragraph']}
                                    for j in range(5)],
                       'claims': [{'claim': 'Fact', 'evidence_id': next(iter(evidence_catalog([{'url': url, 'text': text}])))} for _ in range(3)],
                       'facts': [{'label': 'Dato', 'value': 'Valor'} for _ in range(6)],
                       'related_urls': [e['url'] for e in catalog]}
            replies.extend([article, {'approved': True, 'coverage_complete': True, 'title_in_spanish': True, 'issues': [],
                                     'claim_checks': [{'claim_index': n, 'supported': True} for n in range(3)]}])
        def topic(category, config, existing):
            i = CATEGORIES.index(category)
            return {'title': titles[i], 'person': 'Grace Hopper' if category == 'Biografías' else '',
                    'sources': ['https://openai.com/source-' + str(i)], 'date': datetime.now(timezone.utc).isoformat()}
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ['templates', 'evidence', 'editorial']:
                shutil.copytree(ROOT / name, root / name, ignore=shutil.ignore_patterns('__pycache__'))
            shutil.copy(ROOT / 'config.json', root / 'config.json')
            (root / 'data').mkdir()
            (root / 'data/existing.json').write_text(json.dumps(catalog), encoding='utf-8')
            (root / 'data/state.json').write_text('{"calls":{},"records":[]}', encoding='utf-8')
            with patch.object(agent, 'ROOT', root), patch.object(agent, 'Blogger', return_value=blogger), \
                 patch.object(agent, 'discover', side_effect=topic), patch.object(agent, 'image_for', side_effect=lambda topic, category, *args, **kwargs: dict(image, url='https://example.org/photo-' + str(CATEGORIES.index(category)) + '.jpg')), \
                 patch.object(agent, 'source', side_effect=lambda url, config: {'url': url, 'text': text, 'title': 'Official', 'retrieved_at': 'now', 'sha256': 'test'}), \
                 patch.object(agent.Models, 'call', side_effect=replies) as model:
                run('draft')
                ids = [p['id'] for p in posts[2:]]
                self.assertEqual(len(set(ids)), 5)
                self.assertEqual(blogger.draft.call_count, 5)
                self.assertEqual(model.call_count, 10)
                run('draft')
                self.assertEqual(blogger.draft.call_count, 5)
                self.assertEqual(model.call_count, 10)
                self.assertEqual(json.loads((root / 'run/result.json').read_text())['remote_posts'], ids)
                blogger.publish.assert_not_called()
                self.assertEqual(posts[:2], old)

    def test_partial_publish_continues_after_category_key_error(self):
        from editorial import agent
        titles = ['La memoria de las máquinas', 'Codex transforma el trabajo diario',
                  'Comunicaciones cuánticas seguras', 'Grace Hopper y su legado', 'Inflación y decisiones monetarias']
        blogger = Mock()
        blogger.refresh_token_expires_in = None
        blogger.posts.return_value = []
        blogger.publish.side_effect = [None, Blocked('Blogger temporalmente no disponible'), None, None]
        posts = []
        def insert(article, category, content, key):
            post = {'id': str(len(posts) + 1), 'title': article['title'], 'status': 'DRAFT',
                    'content': content + '<!-- mma-slot:' + key + ' -->'}
            posts.append(post)
            return post
        blogger.draft.side_effect = insert
        catalog = [{'title': 'Otro tema', 'url': 'https://moneymeets-ai.blogspot.com/a'},
                   {'title': 'Segundo tema', 'url': 'https://moneymeets-ai.blogspot.com/b'}]
        text = 'literal evidence from the official primary source'
        long_text = ' '.join(['análisis'] * 600)
        image = {'url': 'https://example.org/i.jpg', 'alt': 'Photo', 'author': 'Author',
                 'source_url': 'https://example.org/', 'license_url': 'https://creativecommons.org/licenses/by/4.0/',
                 'license': 'CC BY 4.0', 'changes': 'Sin cambios', 'reviewed_by': 'test',
                 'reviewed_at': '2026-11-05'}
        replies = []
        topics = {}
        for i, category in enumerate(CATEGORIES):
            url = 'https://openai.com/source-' + str(i)
            topics[category] = (
                {'title': titles[i], 'person': 'Grace Hopper' if category == 'Biografías' else '',
                 'sources': [url],
                 'date': datetime.now(timezone.utc).isoformat()},
                [{'url': url, 'text': text, 'title': 'Official', 'retrieved_at': 'now', 'sha256': 'test'}])
            if category == 'Biografías':
                continue
            article = {'title': titles[i], 'lead': 'Lead',
                       'person': 'Grace Hopper' if category == 'Biografías' else '',
                       'sections': [{'heading': 'Section', 'paragraphs': [long_text]} for _ in range(5)],
                       'claims': [{'claim': 'Fact', 'evidence_id': next(iter(evidence_catalog(
                           [{'url': url, 'text': text}])))} for _ in range(3)],
                       'facts': [{'label': 'Dato', 'value': 'Valor'} for _ in range(6)],
                       'related_urls': [entry['url'] for entry in catalog]}
            replies.extend([article, {'approved': True, 'coverage_complete': True,
                                     'title_in_spanish': True, 'issues': [],
                                     'claim_checks': [{'claim_index': n, 'supported': True}
                                                      for n in range(3)]}])

        def verified_topic(category, config, existing):
            if category == 'Biografías':
                raise KeyError('missing biography field')
            return topics[category]

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ['templates', 'evidence', 'editorial']:
                shutil.copytree(ROOT / name, root / name, ignore=shutil.ignore_patterns('__pycache__'))
            shutil.copy(ROOT / 'config.json', root / 'config.json')
            shutil.copy(ROOT / 'validation.json', root / 'validation.json')
            (root / 'data').mkdir()
            (root / 'data/existing.json').write_text(json.dumps(catalog), encoding='utf-8')
            (root / 'data/state.json').write_text('{"calls":{},"records":[]}', encoding='utf-8')
            with patch.object(agent, 'ROOT', root), patch.object(agent, 'Blogger', return_value=blogger), \
                 patch.object(agent, 'activation_valid'), patch.object(agent, 'verified_topic', side_effect=verified_topic), \
                 patch.object(agent, 'image_for', side_effect=lambda topic, category, *args, **kwargs:
                              dict(image, url='https://example.org/photo-' + str(CATEGORIES.index(category)) + '.jpg')), \
                 patch.object(agent.Models, 'call', side_effect=replies), \
                 patch.dict(os.environ, {'ENABLE_PUBLISH': 'true', 'FREE_TIER_CONFIRMED': 'true'}):
                failed = run('publish')

            result = json.loads((root / 'run/result.json').read_text(encoding='utf-8'))
            self.assertIn('Biografías', failed)
            self.assertIn('KeyError', failed['Biografías'])
            self.assertIn('Herramientas de IA', failed)
            self.assertIn('Publicación no confirmada', failed['Herramientas de IA'])
            self.assertEqual(result['prepared'], 4)
            self.assertEqual(len(result['remote_posts']), 4)
            self.assertEqual(blogger.draft.call_count, 4)
            self.assertEqual(blogger.publish.call_count, 4)
            self.assertEqual(result['published'], 3)

    def test_partial_run_succeeds_only_when_an_entry_was_written(self):
        import sys
        from contextlib import redirect_stdout
        from io import StringIO
        from editorial import agent

        def invoke(mode, result, incomplete):
            with tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                def partial_run(_mode):
                    agent.save('run/result.json', result)
                    return incomplete
                with patch.object(agent, 'ROOT', root), patch.object(agent, 'run', side_effect=partial_run), \
                     patch.object(sys, 'argv', ['editorial.agent', '--mode', mode]), \
                     redirect_stdout(StringIO()):
                    return agent.main()

        self.assertEqual(invoke('publish', {'published': 3}, {'Economía': 'budget'}), 0)
        self.assertEqual(invoke('draft', {'drafted': 2}, {'Economía': 'budget'}), 0)
        self.assertEqual(invoke('publish', {'published': 0}, {'IA': 'blocked'}), 1)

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

    def test_redirect_mapping_keeps_literal_evidence_required(self):
        article = {'title': 'Test', 'lead': 'Lead', 'sections': [{}] * 5,
                   'claims': [{'source_url': 'https://deepmind.google/announcement', 'quote': 'verified literal primary evidence'}] * 3}
        sources = [{'url': 'https://blog.google/announcement', 'text': 'verified literal primary evidence'}]
        resolve_source_references(article, {'sources': ['https://deepmind.google/announcement']}, sources)
        evidence_valid(article, sources)
        article['claims'][0]['quote'] = 'invented claim still blocked'
        with self.assertRaises(Blocked):
            evidence_valid(article, sources)

    def test_valid_literal_evidence(self):
        a = {'title': 'Test', 'lead': 'Lead', 'sections': [{}] * 5,
             'claims': [{'claim': 'test', 'quote': 'literal evidence from document', 'source_url': 'https://nist.gov/a'}] * 3}
        evidence_valid(a, [{'url': 'https://nist.gov/a', 'text': 'Here is literal evidence from document.'}])

    def test_literal_evidence_normalizes_unicode_spaces_only(self):
        a = {'title': 'Test', 'lead': 'Lead', 'sections': [{}] * 5,
             'claims': [{'claim': 'test', 'quote': 'Un dato con espacio exacto',
                         'source_url': 'https://nist.gov/a'}] * 3}
        evidence_valid(a, [{'url': 'https://nist.gov/a',
                            'text': 'Un dato con\u00a0espacio exacto.'}])
        a['claims'][0] = {'claim': 'test', 'quote': 'Un dato con espacio inventado',
                          'source_url': 'https://nist.gov/a'}
        with self.assertRaises(Blocked):
            evidence_valid(a, [{'url': 'https://nist.gov/a',
                                'text': 'Un dato con\u00a0espacio exacto.'}])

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
        old_date = (datetime.now(timezone.utc) - timedelta(days=30)).isoformat()
        historical = render(a, 'IA', image, [], existing, old_date)
        self.assertIn('Contexto histórico', historical)
        self.assertIn('no es una noticia reciente', historical)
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

