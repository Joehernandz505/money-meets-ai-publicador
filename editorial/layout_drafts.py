"""Four explicit layout-only canaries. Never invokes Gemini or publishes."""
import hashlib
import json
import os
from bs4 import BeautifulSoup
from .agent import Blogger, ROOT, read, require


def build(category, sample):
    soup = BeautifulSoup((ROOT / 'evidence' / sample).read_text(encoding='utf-8'), 'html.parser')
    intro = soup.find('p')
    intro.clear()
    intro.append('BORRADOR DE PRUEBA VISUAL. No es una noticia ni una biografía nueva. Sirve para validar la plantilla existente de ' + category + '. No publicar.')
    figure = soup.find('figure')
    template = (ROOT / 'templates' / (category + '.html')).read_text(encoding='utf-8')
    lead = intro.get_text()
    image = ''.join(str(x) for x in figure.contents)
    body = ''.join('<h2>Sección de prueba ' + str(i) + '</h2><p>Contenido de prueba para revisar espaciado, tipografía y adaptación móvil. No contiene datos editoriales nuevos.</p>' for i in range(1, 6))
    facts = ''.join('<p><strong>' + label + ':</strong> Campo de prueba, sin dato biográfico.</p>' for label in ['Nacimiento', 'Lugar', 'Formación', 'Aporte principal', 'Proyectos', 'Perfil actualizado'])
    replacements = {'lead': lead, 'image': image, 'body': body, 'facts': facts,
                    'sources': '<strong>Prueba técnica:</strong> maquetación derivada del HTML ya publicado. Fuentes de noticias pendientes; no publicar.',
                    'related': '<li><a href="https://moneymeets-ai.blogspot.com/">Volver al blog</a></li>'}
    for key, value in replacements.items():
        template = template.replace('{{' + key + '}}', value)
    return template


def main():
    blogger = Blogger(read('config.json'))
    posts = blogger.posts()
    results = []
    for category, sample in [('IA', 'post-3.html'), ('Economía', 'post-2.html'), ('Tecnología', 'post-1.html'), ('Biografías', 'post-0.html')]:
        key = 'layout-v1-' + hashlib.sha256(category.encode()).hexdigest()[:12]
        marker = '<!-- mma-slot:' + key + ' -->'
        matches = [p for p in posts if marker in p.get('content', '')]
        require(len(matches) <= 1, 'Más de un borrador de la misma prueba; revisar')
        if matches:
            post = matches[0]
            require(post.get('status') == 'DRAFT', 'La prueba aparece pública; detener y revisar')
        else:
            post = blogger.draft({'title': '[PRUEBA VISUAL — NO PUBLICAR] ' + category}, category, build(category, sample), key)
        results.append({'category': category, 'id': post['id'], 'status': post['status'], 'reused': bool(matches)})
    summary = json.dumps(results, ensure_ascii=False, indent=2)
    print(summary)
    if os.getenv('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as out:
            out.write('## Cuatro pruebas de plantilla, SOLO BORRADORES\n```json\n' + summary + '\n```\nNo equivalen a validación factual de artículos Gemini.\n')


if __name__ == '__main__':
    main()
