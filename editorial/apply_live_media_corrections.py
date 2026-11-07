"""Apply the owner's named media/title corrections; never insert or republish."""
import hashlib
import json
import os
import re
from datetime import datetime
from zoneinfo import ZoneInfo

from .agent import (Blogger, ROOT, read, save, require, image_for, render_image,
                    bundle_fingerprint, spanish_title_valid)
from .image_identity import image_keys, used_image_keys, hero_image, unique_batch

TARGETS = {'555619855931325802', '5633923138893261892'}


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def replace_hero(content, image, category):
    match = re.search(r'<img\b[^>]*>.*?</figcaption>', content, re.I | re.S)
    require(match, 'No se reconoce la imagen y crédito originales; no sobrescribir')
    return content[:match.start()] + render_image(image, category) + content[match.end():]


def main():
    require(os.getenv('APPLY_LIVE_MEDIA_CORRECTIONS') == 'true', 'Corrección de entradas LIVE no habilitada')
    corrections = read('data/live-media-corrections.json')
    require({c['id'] for c in corrections} == TARGETS and len(corrections) == 2, 'La corrección solo autoriza las dos entradas nombradas')
    state, config = read('data/state.json'), read('config.json')
    blogger = Blogger(config)
    posts = {post['id']: post for post in blogger.posts()}
    excluded = used_image_keys(state['records'], list(posts.values()))
    plan = []
    for correction in corrections:
        post = posts.get(correction['id'])
        require(post and post['status'] == 'LIVE', 'Entrada publicada no encontrada')
        require(post['url'] == correction['url'], 'El enlace de la entrada cambió')
        image = image_for(correction['image_topic'], correction['category'])
        current_hash = digest(post['content'])
        already_applied = (current_hash == correction['new_content_sha256']
                           and post['title'] == correction['new_title'])
        require(spanish_title_valid(correction['new_title']), 'Título corregido no está en español')
        if not already_applied:
            require(current_hash == correction['expected_content_sha256']
                    and post['title'] == correction['expected_title'], 'La entrada fue editada fuera del plan; revisar sin sobrescribir')
            require(not image_keys(image).intersection(excluded), 'La nueva fotografía ya se usa en otra entrada')
            content = replace_hero(post['content'], image, correction['category'])
            require(digest(content) == correction['new_content_sha256'], 'El reemplazo no coincide con el cambio auditado')
        else:
            content = post['content']
        records = [r for r in state['records'] if r['id'] == post['id']]
        require(records and records[-1]['content_sha256'] in
                (correction['expected_content_sha256'], correction['new_content_sha256']), 'Registro de contenido no coincide')
        excluded.update(image_keys(image))
        plan.append((correction, post, image, content, records[-1], already_applied))
    # Preview the complete corrected day before the first PATCH.
    corrected = dict(posts)
    for correction, post, image, content, record, applied in plan:
        corrected[post['id']] = dict(post, content=content)
    day_keys = {record['day'] for *_, record, applied in plan}
    day_ids = {r['id'] for r in state['records'] if r['day'] in day_keys}
    require(unique_batch([], [corrected[i] for i in day_ids if i in corrected]), 'El día corregido conserva imágenes repetidas')
    results = []
    for correction, post, image, content, record, applied in plan:
        if not applied:
            latest = blogger.request('GET', '/posts/' + post['id'], params={'view': 'ADMIN'})
            require(digest(latest['content']) == correction['expected_content_sha256']
                    and latest['status'] == 'LIVE' and latest['title'] == correction['expected_title'],
                    'La entrada cambió antes del PATCH; no sobrescribir')
            blogger.request('PATCH', '/posts/' + post['id'], json={
                'title': correction['new_title'], 'content': content})
        verified = blogger.request('GET', '/posts/' + post['id'], params={'view': 'ADMIN'})
        require(verified['status'] == 'LIVE' and verified['url'] == post['url']
                and datetime.fromisoformat(verified['published']) == datetime.fromisoformat(post['published']),
                'Estado, URL o fecha original cambiaron')
        require(verified['title'] == correction['new_title']
                and digest(verified['content']) == correction['new_content_sha256'], 'Blogger no conservó la corrección exacta')
        record['content_sha256'] = digest(verified['content'])
        record['image'] = image
        record['title'] = verified['title']
        record['media_corrected_at'] = datetime.now(ZoneInfo('America/Managua')).isoformat()
        save('data/state.json', state)
        path = 'data/prepared/' + record['day'] + '/' + record['key'] + '.json'
        if (ROOT / path).exists():
            bundle = read(path)
            bundle['article']['title'], bundle['image'] = verified['title'], image
            marker = '<!-- mma-slot:' + record['key'] + ' -->'
            require(verified['content'].endswith(marker), 'Marcador de recuperación no reconocido')
            bundle['content'] = verified['content'].removesuffix(marker)
            bundle['editorial_audit'] = {'reviewed_by': 'Codex: revisión de IA, no humana',
                'notes': ['Imagen y créditos verificados; texto del cuerpo y enlace preservados.',
                          'Título comprobado en español; hechos del artículo sin cambios.']}
            bundle['review']['title_in_spanish'] = True
            bundle['validation_sha256'] = bundle_fingerprint(bundle)
            save(path, bundle)
        results.append({'id': post['id'], 'title': verified['title'], 'url': verified['url'],
                        'status': verified['status'], 'published': verified['published'],
                        'image': image['url'], 'already_applied': applied})
    save('evidence/live-media-correction-2026-11-07.json', {'results': results})
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
