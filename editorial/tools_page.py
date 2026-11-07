"""Keep the designed tools landing page synchronized with live Blogger posts."""
import json
import re
from html import escape
from pathlib import Path
from bs4 import BeautifulSoup
from editorial.agent import Blogger

PAGE_ID = '7713308265797397318'
PAGE_URL = 'https://moneymeets-ai.blogspot.com/p/herramientas-de-ia.html'
LABEL = 'Herramientas de IA'
LABEL_URL = 'https://moneymeets-ai.blogspot.com/search/label/Herramientas%20de%20IA'


def replace_grid(content, cards):
    openings = list(re.finditer(r'<div\b[^>]*\bid=[\"\']mma-tools-feed[\"\'][^>]*>', content))
    if len(openings) != 1:
        raise ValueError('Expected exactly one tools feed; page left untouched')
    start = openings[0].end()
    depth = 1
    for token in re.finditer(r'</?div\b[^>]*>', content[start:], re.I):
        depth += -1 if token.group().startswith('</') else 1
        if depth == 0:
            return content[:start] + cards + content[start + token.start():]
    raise ValueError('Unclosed tools feed; page left untouched')


def render_cards(posts):
    live = sorted((p for p in posts if p.get('status') == 'LIVE' and LABEL in p.get('labels', [])),
                  key=lambda p: (p.get('published', ''), p['id']), reverse=True)
    cards = []
    for post in live:
        soup = BeautifulSoup(post.get('content', ''), 'html.parser')
        title, url = escape(post['title'], quote=True), escape(post['url'], quote=True)
        if not post['url'].startswith('https://moneymeets-ai.blogspot.com/'):
            raise ValueError('Unexpected post URL')
        image = soup.find('img', src=True)
        media = ''
        if image and image['src'].startswith('https://'):
            media = f'<a aria-label="{title}" class="card-media" href="{url}"><img alt="{title}" decoding="async" loading="lazy" src="{escape(image["src"], quote=True)}"></a>'
        paragraph = next((p.get_text(' ', strip=True) for p in soup.find_all('p') if len(p.get_text(' ', strip=True)) > 60), '')
        lead = escape(paragraph[:157] + ('…' if len(paragraph) > 157 else ''))
        date = escape(post.get('published', '')[:10])
        cards.append(f'<article class="card">{media}<a class="tag" href="{LABEL_URL}">{LABEL}</a><h3><a href="{url}">{title}</a></h3><p>{lead}</p><div class="meta"><a class="author-link" href="https://moneymeets-ai.blogspot.com/p/autor-joe.html" rel="author">Joe</a><span>{date}</span></div></article>')
    if not live:
        raise ValueError('No live tools posts; refuse to empty the page')
    return ''.join(cards), [p['id'] for p in live]


def sync(blogger):
    path = '/pages/' + PAGE_ID
    page = blogger.request('GET', path, params={'view': 'ADMIN'})
    if page.get('url') != PAGE_URL or page.get('status') != 'LIVE':
        raise ValueError('Unexpected tools page identity or status')
    cards, ids = render_cards(blogger.posts())
    content = replace_grid(page['content'], cards)
    if content != page['content']:
        fresh = blogger.request('GET', path, params={'view': 'ADMIN'})
        if fresh['content'] != page['content']:
            raise ValueError('Page changed during synchronization; retry next run')
        updated = blogger.request('PATCH', path, json={'content': content})
        if updated.get('url') != PAGE_URL or updated.get('content') != content:
            raise ValueError('Page update verification failed')
    result = {'page': PAGE_URL, 'post_ids': ids, 'count': len(ids), 'changed': content != page['content']}
    print(json.dumps(result, ensure_ascii=False))
    return result


if __name__ == '__main__':
    sync(Blogger(json.loads(Path('config.json').read_text())))
