"""Create ten recoverable tool guides as Blogger drafts; never auto-publish."""
import time
import requests
import hashlib
import html
import json
from pathlib import Path
from .agent import Blogger, read, Blocked, duplicate
def main():
    blogger = Blogger(read('config.json'))
    posts = blogger.posts()
    result = []
    template = Path('templates/Herramientas de IA.html').read_text()
    for article in read('data/tool-guides-2026-11-08.json'):
        # A retired draft must never override an existing editorial guide.
        same_title = [p for p in posts if duplicate(article['title'], [p])]
        if same_title:
            live = [p for p in same_title if p.get('status') == 'LIVE']
            post = (live or same_title)[0]
            result.append({'id': post['id'], 'title': post['title'],
                           'status': post['status'], 'url': post.get('url', ''),
                           'action': 'existing-guide-preserved'})
            continue
        marker = 'tool-guide-2026-11-08-' + article['slug']
        matches = [p for p in posts if '<!-- mma-slot:' + marker + ' -->' in p.get('content','')]
        if len(matches) > 1:
            raise RuntimeError('Duplicate guide marker')
        if matches:
            post = matches[0]
            result.append({'id':post['id'],'title':post['title'],'status':post['status'],'url':post.get('url','')})
            continue
        esc = html.escape
        body = ''.join('<h2>'+esc(s['heading'])+'</h2><p>'+esc(s['text'])+'</p>' for s in article['sections'])
        body += '<h2>Preguntas frecuentes</h2>' + ''.join('<h3>'+esc(f['q'])+'</h3><p>'+esc(f['a'])+'</p>' for f in article['faq'])
        related = ''.join('<li><a href="'+esc(p['url'],quote=True)+'">'+esc(p['title'])+'</a></li>' for p in [p for p in posts if p.get('status')=='LIVE' and 'Herramientas de IA' in p.get('labels',[]) and p.get('url')][:3])
        values = {'lead':esc(article['lead']), 'image':'', 'body':body, 'sources':'Fuente oficial: <a href="'+esc(article['source'],quote=True)+'">'+esc(article['tool'])+'</a>. Consulta: 8 de noviembre de 2026.', 'related':related}
        content = template
        for key,value in values.items():
            content = content.replace('{{'+key+'}}',value)
        content += '<!-- SEO description: '+esc(article['description'])+' -->'
        content += '<!-- Official-source guide; no independent product testing claimed. -->'
        post = None
        for attempt in range(4):
            try:
                post = blogger.draft(article,'Herramientas de IA',content,marker)
                break
            except Blocked as error:
                if 'HTTP 429' not in str(error) or attempt == 3:
                    raise
                time.sleep(65 * (attempt + 1))
                remote = blogger.posts()
                recovered = [p for p in remote if '<!-- mma-slot:' + marker + ' -->' in p.get('content','')]
                if recovered:
                    post = recovered[0]
                    break
        posts.append(post)
        time.sleep(15)
        result.append({'id':post['id'],'title':post['title'],'status':post['status'],'url':post.get('url','')})
    Path('evidence/tool-guides-2026-11-08.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
    print(json.dumps(result,ensure_ascii=False))
def publish_with_backoff(blogger, post_id):
    for attempt in range(4):
        current = next(p for p in blogger.posts() if p['id'] == post_id)
        if current['status'] == 'LIVE':
            return current
        if current['status'] != 'DRAFT':
            raise RuntimeError('Unexpected post status')
        try:
            return blogger.publish(post_id)
        except Blocked as error:
            if 'HTTP 429' not in str(error) or attempt == 3:
                raise
            time.sleep(65 * (attempt + 1))
if __name__ == '__main__':
    main()
