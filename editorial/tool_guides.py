"""Create ten recoverable tool guides as Blogger drafts; never auto-publish."""
import hashlib
import html
import json
from pathlib import Path
from .agent import Blogger, read
def main():
    blogger = Blogger(read('config.json'))
    posts = blogger.posts()
    result = []
    template = Path('templates/Herramientas de IA.html').read_text()
    for article in read('data/tool-guides-2026-11-08.json'):
        marker = 'tool-guide-2026-11-08-' + article['slug']
        matches = [p for p in posts if '<!-- mma-slot:' + marker + ' -->' in p.get('content','')]
        if len(matches) > 1:
            raise RuntimeError('Duplicate guide marker')
        if matches:
            result.append({'id':matches[0]['id'],'title':matches[0]['title'],'status':matches[0]['status']})
            continue
        esc = html.escape
        body = ''.join('<h2>'+esc(s['heading'])+'</h2><p>'+esc(s['text'])+'</p>' for s in article['sections'])
        body += '<h2>Preguntas frecuentes</h2>' + ''.join('<h3>'+esc(f['q'])+'</h3><p>'+esc(f['a'])+'</p>' for f in article['faq'])
        related = ''.join('<li><a href="'+esc(p['url'],quote=True)+'">'+esc(p['title'])+'</a></li>' for p in posts if p.get('status')=='LIVE' and 'Herramientas de IA' in p.get('labels',[]) and p.get('url'))
        values = {'lead':esc(article['lead']), 'image':'', 'body':body, 'sources':'Fuente oficial: <a href="'+esc(article['source'],quote=True)+'">'+esc(article['tool'])+'</a>. Consulta: 8 de noviembre de 2026.', 'related':related}
        content = template
        for key,value in values.items():
            content = content.replace('{{'+key+'}}',value)
        content += '<!-- SEO description: '+esc(article['description'])+' -->'
        content += '<!-- Editorial review: source verified; original illustration and visual review pending. -->'
        post = blogger.draft(article,'Herramientas de IA',content,marker)
        result.append({'id':post['id'],'title':post['title'],'status':post['status']})
    Path('evidence/tool-guides-2026-11-08.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
    print(json.dumps(result,ensure_ascii=False))
if __name__ == '__main__':
    main()
