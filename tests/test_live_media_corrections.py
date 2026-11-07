from copy import deepcopy
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from editorial import apply_live_media_corrections as repair
from editorial.agent import Blocked


class LiveMediaCorrectionTests(unittest.TestCase):
    def fixtures(self):
        posts, records, corrections, images = [], [], [], {}
        for i, post_id in enumerate(sorted(repair.TARGETS)):
            image = {'url': f'https://example.org/new-{i}.jpg', 'source_url': f'https://example.org/photo-{i}',
                     'license': 'CC0', 'license_url': 'https://creativecommons.org/publicdomain/zero/1.0/',
                     'author': 'Photographer', 'changes': 'Sin cambios', 'alt': 'Fotografía'}
            content = f'<img src="https://example.org/old-{i}.jpg"><figcaption>Old credit</figcaption><p>Texto intacto.</p><!-- mma-slot:key-{i} -->'
            post = {'id': post_id, 'status': 'LIVE', 'title': 'Título anterior', 'content': content,
                    'published': '2026-11-07T14:00:00-06:00', 'url': f'https://example.org/post-{i}'}
            posts.append(post)
            records.append({'id': post_id, 'key': f'key-{i}', 'day': '2026-11-07',
                            'content_sha256': repair.digest(content), 'image': {'url': f'https://example.org/old-{i}.jpg'}})
            corrections.append({'id': post_id, 'category': 'Tecnología', 'url': post['url'],
                'expected_title': post['title'], 'expected_content_sha256': repair.digest(content),
                'new_title': 'Título corregido en español', 'image_topic': f'image-{i}',
                'new_content_sha256': repair.digest(repair.replace_hero(content, image, 'Tecnología'))})
            images[f'image-{i}'] = image
        return posts, {'records': records}, corrections, images

    def test_replaces_only_hero_and_credit_without_changing_prose_or_marker(self):
        posts, state, corrections, images = self.fixtures()
        result = repair.replace_hero(posts[0]['content'], images['image-0'], 'Tecnología')
        self.assertTrue(result.endswith('<p>Texto intacto.</p><!-- mma-slot:key-0 -->'))
        self.assertNotIn('old-0.jpg', result)

    def test_live_patch_preserves_publication_url_and_is_idempotent(self):
        posts, state, corrections, images = self.fixtures()
        blogger = Mock()
        blogger.posts.side_effect = lambda: deepcopy(posts)
        patches = []
        def request(method, path, **kwargs):
            post = next(p for p in posts if path == '/posts/' + p['id'])
            if method == 'PATCH':
                self.assertEqual(set(kwargs['json']), {'title', 'content'})
                patches.append(path)
                post.update(kwargs['json'])
            else:
                self.assertEqual(method, 'GET')
            return deepcopy(post)
        blogger.request.side_effect = request
        values = {'data/live-media-corrections.json': corrections, 'data/state.json': state, 'config.json': {}}
        with tempfile.TemporaryDirectory() as directory, \
             patch.dict(os.environ, {'APPLY_LIVE_MEDIA_CORRECTIONS': 'true'}), \
             patch.object(repair, 'ROOT', Path(directory)), \
             patch.object(repair, 'read', side_effect=lambda path: values[path]), \
             patch.object(repair, 'save'), patch.object(repair, 'Blogger', return_value=blogger), \
             patch.object(repair, 'image_for', side_effect=lambda topic, category: images[topic]):
            repair.main()
            repair.main()
        self.assertEqual(len(patches), 2)
        for post in posts:
            self.assertEqual(post['status'], 'LIVE')
            self.assertEqual(post['published'], '2026-11-07T14:00:00-06:00')
            self.assertIn('<p>Texto intacto.</p>', post['content'])

    def test_external_edit_blocks_the_complete_plan_before_patch(self):
        posts, state, corrections, images = self.fixtures()
        posts[1]['content'] += '<p>Edición del propietario</p>'
        blogger = Mock()
        blogger.posts.return_value = posts
        values = {'data/live-media-corrections.json': corrections, 'data/state.json': state, 'config.json': {}}
        with patch.dict(os.environ, {'APPLY_LIVE_MEDIA_CORRECTIONS': 'true'}), \
             patch.object(repair, 'read', side_effect=lambda path: values[path]), \
             patch.object(repair, 'Blogger', return_value=blogger), \
             patch.object(repair, 'image_for', side_effect=lambda topic, category: images[topic]), \
             self.assertRaisesRegex(Blocked, 'editada fuera del plan'):
            repair.main()
        blogger.request.assert_not_called()

    def test_missing_credit_structure_does_not_guess_a_replacement(self):
        with self.assertRaises(Blocked):
            repair.replace_hero('<img src="https://example.org/photo.jpg"><p>Body</p>', {}, 'IA')
