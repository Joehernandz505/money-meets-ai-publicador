"""Read-only five-category topic preflight; no generation or Blogger writes."""
import json
from .agent import (Blogger, CATEGORIES, Blocked, discover, news_current,
                    read, remote_catalog, source)


def main():
    config = read('config.json')
    if config['categories'] != CATEGORIES:
        raise Blocked('Configuración no contiene las cinco categorías autorizadas')
    posts = Blogger(config).posts()
    existing = read('data/existing.json') + remote_catalog(posts, config)
    topics, failures = [], []
    for category in CATEGORIES:
        try:
            topic = discover(category, config, existing)
            news_current(category, topic.get('date'), config)
            sources = [source(url, config) for url in topic['sources']]
            topics.append({'category': category, 'title': topic['title'],
                           'original_date': topic.get('date'),
                           'source_urls': [s['url'] for s in sources]})
            existing.append({'title': topic['title'], 'url': '',
                             'source_urls': topic['sources'] + [s['url'] for s in sources]})
        except Exception as error:
            # Do not expose HTTP request headers or secret-bearing exception details.
            failures.append({'category': category, 'error': str(error) if isinstance(error, Blocked) else type(error).__name__})
    print(json.dumps({'read_only': True, 'published': sum(p.get('status') == 'LIVE' for p in posts),
                      'drafts': sum(p.get('status') == 'DRAFT' for p in posts),
                      'topics': topics, 'failures': failures,
                      'content_batch_validated': False}, ensure_ascii=False, indent=2), flush=True)
    if failures:
        raise Blocked('Preflight incompleto; no se generó ni publicó contenido')


if __name__ == '__main__':
    main()
