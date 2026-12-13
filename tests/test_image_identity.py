import unittest
from datetime import datetime
from unittest.mock import Mock, patch
from zoneinfo import ZoneInfo

from editorial import agent
from editorial.image_identity import (asset_key, image_keys, used_image_keys,
                                      unique_batch, editorial_photo_allowed)


class ImageIdentityTests(unittest.TestCase):
    def test_same_commons_file_across_sizes_hosts_encoding_and_tracking(self):
        urls = ['https://upload.wikimedia.org/wikipedia/commons/a/ab/Foto_de_caf%C3%A9.jpg?utm_source=x',
                'https://thumb.wikimedia.org/wikipedia/commons/thumb/a/ab/Foto_de_caf%C3%A9.jpg/320px-Foto_de_caf%C3%A9.jpg',
                'https://commons.wikimedia.org/wiki/File:Foto_de_caf%C3%A9.jpg',
                'https://commons.wikimedia.org/w/index.php?title=File:Foto_de_caf%C3%A9.jpg&oldid=123']
        self.assertEqual(len({asset_key(url) for url in urls}), 1)

    def test_different_commons_files_are_distinct_and_byte_hash_catches_mirrors(self):
        first = image_keys({'url': 'https://a.example/one.jpg', 'sha256': 'same-bytes'})
        second = image_keys({'url': 'https://b.example/another.jpg', 'sha256': 'same-bytes'})
        self.assertEqual(first.intersection(second), {'sha256:same-bytes'})
        self.assertNotEqual(asset_key('https://commons.wikimedia.org/wiki/File:A.jpg'),
                            asset_key('https://commons.wikimedia.org/wiki/File:B.jpg'))

    def test_history_includes_manual_posts_and_drafts_without_state_records(self):
        posts = [{'status': 'DRAFT', 'content': '<img src="https://example.org/used.jpg">'}]
        self.assertIn(asset_key('https://example.org/used.jpg'), used_image_keys([], posts))

    def test_batch_rejects_duplicate_between_prepared_and_retained(self):
        prepared = [{'image': {'url': 'https://upload.wikimedia.org/wikipedia/commons/a/ab/A.jpg'}}]
        retained = [{'content': '<img src="https://thumb.wikimedia.org/wikipedia/commons/thumb/a/ab/A.jpg/800px-A.jpg">'}]
        self.assertFalse(unique_batch(prepared, retained))

    def test_runtime_stops_whole_duplicate_batch_before_any_remote_write(self):
        day = datetime.now(ZoneInfo('America/Managua')).date().isoformat()
        posts = [{'id': str(i), 'title': 'Noticia de prueba ' + category, 'status': 'DRAFT',
                  'content': '<img src="https://example.org/repeated.jpg"><!-- mma-slot:'
                             + agent.slot(day, category) + ' -->'}
                 for i, category in enumerate(agent.CATEGORIES)]
        blogger = Mock(refresh_token_expires_in=None)
        blogger.posts.return_value = posts
        with patch.object(agent, 'activation_valid'), patch.object(agent, 'Blogger', return_value=blogger), \
             self.assertRaisesRegex(agent.Blocked, 'imágenes repetidas'):
            agent.run('publish')
        blogger.draft.assert_not_called()
        blogger.publish.assert_not_called()

    def test_used_candidate_is_skipped_before_download_and_visual_model_call(self):
        def page(name):
            return {'title': 'File:' + name + '.jpg', 'imageinfo': [{
                'url': 'https://upload.wikimedia.org/wikipedia/commons/a/ab/' + name + '.jpg',
                'descriptionurl': 'https://commons.wikimedia.org/wiki/File:' + name + '.jpg',
                'extmetadata': {key: {'value': value} for key, value in {
                    'LicenseShortName': 'CC BY 4.0', 'Artist': 'Author',
                    'LicenseUrl': 'https://creativecommons.org/licenses/by/4.0/',
                    'ImageDescription': 'Computer'}.items()}}]}
        response = Mock()
        response.json.return_value = {'query': {'pages': {'1': page('Used'), '2': page('New')}}}
        photo = Mock(ok=True, content=b'photo', headers={'Content-Type': 'image/jpeg'})
        models = Mock()
        models.call.return_value = {'clean': True, 'relevant': True, 'alt': 'Equipo'}
        excluded = image_keys({'url': 'https://thumb.wikimedia.org/wikipedia/commons/thumb/a/ab/Used.jpg/500px-Used.jpg'})
        with patch.object(agent.SESSION, 'get', side_effect=[response, photo]) as get:
            result = agent.commons_image('computer', 'IA', models, excluded_images=excluded)
        self.assertTrue(result['url'].endswith('/New.jpg'))
        self.assertEqual(get.call_count, 2)
        self.assertEqual(models.call.call_count, 1)

    def test_biography_search_skips_portraits_without_identity_metadata(self):
        def page(title, description, index):
            return {'title': title, 'index': index, 'imageinfo': [{
                'url': 'https://upload.wikimedia.org/' + str(index) + '.jpg',
                'thumburl': 'https://thumb.wikimedia.org/' + str(index) + '.jpg',
                'descriptionurl': 'https://commons.wikimedia.org/wiki/' + str(index),
                'extmetadata': {key: {'value': value} for key, value in {
                    'LicenseShortName': 'Public domain',
                    'Artist': 'NASA',
                    'LicenseUrl': 'https://creativecommons.org/publicdomain/mark/1.0/',
                    'ImageDescription': description,
                }.items()},
            }]}

        catalog = Mock()
        catalog.json.return_value = {'query': {'pages': {
            '1': page('File:NASA computing group.jpg', 'NASA computing group portrait', 1),
            '2': page('File:Dorothy Vaughan NASA.jpg', 'Dorothy Vaughan, NASA mathematician', 2),
        }}}
        photos = [
            Mock(ok=True, content=b'first portrait', headers={'Content-Type': 'image/jpeg'}),
            Mock(ok=True, content=b'second portrait', headers={'Content-Type': 'image/jpeg'}),
        ]
        models = Mock()
        models.call.side_effect = [
            {'clean': True, 'relevant': True, 'authentic_portrait': True, 'alt': 'Grupo de NASA'},
            {'clean': True, 'relevant': True, 'authentic_portrait': True, 'alt': 'Retrato de Dorothy Vaughan'},
        ]
        with patch.object(agent.SESSION, 'get', side_effect=[catalog, *photos]) as get:
            result = agent.commons_image(
                'Dorothy Vaughan', 'Biografías', models, subject='Dorothy Vaughan')

        self.assertEqual(result['url'], 'https://thumb.wikimedia.org/2.jpg')
        self.assertEqual(models.call.call_count, 2)
        self.assertEqual(get.call_count, 3)

    def test_investigation_evidence_is_not_generic_editorial_stock(self):
        self.assertFalse(editorial_photo_allowed({'source_url': 'https://commons.wikimedia.org/wiki/File:EFTA00002522_-_Server.jpg'}))
        self.assertTrue(editorial_photo_allowed({'source_url': 'https://commons.wikimedia.org/wiki/File:Cellular_base_station.jpg'}))

    def test_title_translation_preserves_product_names(self):
        self.assertFalse(agent.spanish_title_valid('Cost per task: Usar clasificadores económicos'))
        self.assertTrue(agent.spanish_title_valid('Costo por tarea: cómo elegir modelos Gemini'))
        self.assertTrue(agent.spanish_title_valid('Donald Knuth: algoritmos y TeX'))
