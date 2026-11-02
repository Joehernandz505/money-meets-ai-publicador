"""Apply audited corrections to the four named drafts; never create or publish."""
import hashlib
import json
import os
from .agent import Blogger, ROOT, read, require, save


def digest(content):
    return hashlib.sha256(content.encode()).hexdigest()


def main():
    require(read('validation.json')['approved'] is False, 'Esta corrección pertenece a la validación inicial')
    blogger, state = Blogger(read('config.json')), read('data/state.json')
    posts = {p['id']: p for p in blogger.posts()}
    plan = []
    for correction in read('data/draft-corrections.json'):
        path = (ROOT / correction['bundle']).resolve()
        require(path.is_relative_to(ROOT / 'data' / 'prepared'), 'Ruta de borrador no permitida')
        bundle = read(correction['bundle'])
        records = [r for r in state['records'] if r['id'] == correction['id']]
        require(records and records[-1]['key'] == bundle['key'], 'Registro del borrador no coincide')
        require(correction['id'] in posts, 'Borrador no encontrado en el catálogo administrativo')
        post = posts[correction['id']]
        require(post['status'] == 'DRAFT', 'La entrada ya no es borrador; no modificar')
        content = bundle['content'] + '<!-- mma-slot:' + bundle['key'] + ' -->'
        require(digest(post['content']) == records[-1]['content_sha256'], 'El borrador cambió fuera del agente; revisar sin sobrescribir')
        plan.append((correction, bundle, post, content, records[-1]))
    results = []
    for correction, bundle, post, content, record in plan:
        labels = correction.get('labels', post.get('labels', []))
        if post['content'] != content or post.get('labels', []) != labels:
            post = blogger.request('PATCH', '/posts/' + post['id'], json={
                'title': bundle['article']['title'], 'content': content, 'labels': labels})
        require(post['status'] == 'DRAFT', 'Estado inesperado después de corregir')
        record['content_sha256'] = digest(post['content'])
        record['sources'] = [{k: s[k] for k in ['url', 'retrieved_at', 'sha256']} for s in bundle['sources']]
        record['editorial_corrections'] = bundle.get('editorial_audit', {}).get('notes', [])
        save('data/state.json', state)
        results.append({'id': post['id'], 'category': bundle['category'], 'title': post['title'], 'status': post['status'], 'labels': post.get('labels', [])})
    text = json.dumps(results, ensure_ascii=False, indent=2)
    print(text)
    if os.getenv('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as out:
            out.write('## Correcciones aplicadas SOLO A BORRADORES\n```json\n' + text + '\n```\n')


if __name__ == '__main__':
    main()
