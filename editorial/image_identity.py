"""Stable identities for hero images, independent of Wikimedia thumbnail size."""
import re
import unicodedata
from urllib.parse import parse_qsl, unquote, urlencode, urlparse


def asset_key(url):
    if not isinstance(url, str) or not url:
        return ''
    parsed = urlparse(url)
    host = (parsed.hostname or '').lower()
    path = unicodedata.normalize('NFC', unquote(parsed.path))
    filename = None
    if host in ('upload.wikimedia.org', 'thumb.wikimedia.org'):
        match = re.search(r'/wikipedia/commons/(?:thumb/)?[0-9a-f]/[0-9a-f]{2}/([^/]+)', path, re.I)
        if match:
            filename = match.group(1)
    elif host == 'commons.wikimedia.org':
        for prefix in ('/wiki/File:', '/wiki/Special:FilePath/', '/wiki/Special:Redirect/file/'):
            if path.startswith(prefix):
                filename = path[len(prefix):]
                break
        if path == '/w/index.php':
            title = dict(parse_qsl(parsed.query)).get('title', '')
            if title.startswith('File:'):
                filename = title[5:]
    if filename:
        return 'commons:' + filename.replace('_', ' ').strip().casefold()
    resizing = {'w', 'h', 'width', 'height', 'size', 'quality', 'q', 'fit', 'crop'}
    query = urlencode(sorted((k, v) for k, v in parse_qsl(parsed.query)
                             if not k.lower().startswith('utm_') and k.lower() not in resizing))
    return 'url:' + host + path + ('?' + query if query else '')


def image_keys(image):
    keys = {asset_key(image.get('url'))} - {''}
    source = asset_key(image.get('source_url'))
    if source.startswith('commons:'):
        keys.add(source)
    if image.get('sha256'):
        keys.add('sha256:' + image['sha256'])
    return keys


def editorial_photo_allowed(image):
    text = ' '.join(str(image.get(key, '')) for key in ('url', 'source_url', 'title', 'description'))
    text = unquote(text).replace('_', ' ').casefold()
    return not re.search(r'\befta\d+\b|\bfbi raid\b|\bcrime scene\b|\bcourt evidence\b', text)


def hero_image(content):
    from bs4 import BeautifulSoup
    node = BeautifulSoup(content or '', 'html.parser').find('img', src=True)
    return {'url': node['src']} if node else {}


def used_image_keys(records, posts):
    used = set()
    for record in records:
        used.update(image_keys(record.get('image', {})))
    for post in posts:
        used.update(image_keys(hero_image(post.get('content', ''))))
    return used


def unique_batch(prepared, retained):
    seen = set()
    for image in ([item['image'] for item in prepared]
                  + [hero_image(post.get('content', '')) for post in retained]):
        keys = image_keys(image)
        if not keys or keys.intersection(seen):
            return False
        seen.update(keys)
    return True
