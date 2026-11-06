"""Read-only connection checks. Does not generate, insert or publish articles."""
import json
import os
from .agent import Blogger, Blocked, SESSION, read


def main():
    result = {'blogger': 'not_checked', 'gemini_key_present': bool(os.getenv('GEMINI_API_KEY')),
              'free_tier_confirmed': os.getenv('FREE_TIER_CONFIRMED') == 'true',
              'publication_enabled': os.getenv('ENABLE_PUBLISH') == 'true',
              'initial_validation': read('validation.json')['approved']}
    try:
        blogger = Blogger(read('config.json'))
        result['blogger'] = 'connected'
        result['blogger_client_project_number'] = os.environ['BLOGGER_CLIENT_ID'].split('-')[0]
        result['refresh_token_expires_in'] = blogger.refresh_token_expires_in
        result['refresh_token_short_lived'] = bool(blogger.refresh_token_expires_in and blogger.refresh_token_expires_in <= 7 * 86400)
        posts = blogger.posts()
        result['existing_posts_including_drafts'] = len(posts)
        result['published_posts'] = sum(p.get('status') == 'LIVE' for p in posts)
        result['draft_posts'] = sum(p.get('status') == 'DRAFT' for p in posts)
        tracked = {r['id'] for r in read('data/state.json')['records']}
        result['tracked_editorial_posts'] = [{'id': p['id'], 'title': p['title'], 'status': p['status']} for p in posts if p['id'] in tracked]
    except Exception as error:
        result['blogger'] = str(error) if isinstance(error, Blocked) else 'connection_failed'
    if result['gemini_key_present']:
        try:
            response = SESSION.get('https://generativelanguage.googleapis.com/v1beta/models',
                                   headers={'x-goog-api-key': os.environ['GEMINI_API_KEY']}, timeout=30)
            result['gemini_models_http'] = response.status_code
            if response.ok:
                models = response.json().get('models', [])
                result['configured_model_available'] = any(m['name'] == 'models/' + read('config.json')['gemini_model'] for m in models)
                result['text_generation_models'] = [{'name': m['name'], 'methods': m.get('supportedGenerationMethods', [])} for m in models if 'generateContent' in m.get('supportedGenerationMethods', [])]
        except Exception:
            result['gemini_models_http'] = 'connection_failed'
    print(json.dumps(result, ensure_ascii=False, indent=2))
    summary = os.getenv('GITHUB_STEP_SUMMARY')
    if summary:
        with open(summary, 'a', encoding='utf-8') as out:
            out.write('## Read-only readiness\n```json\n' + json.dumps(result, ensure_ascii=False, indent=2) + '\n```\n')
    if (result['blogger'] != 'connected' or result.get('refresh_token_expires_in') is not None
            or result.get('configured_model_available') is not True):
        raise SystemExit('Readiness incompleto: revisar el resultado, no solo el estado del workflow')


if __name__ == '__main__':
    main()
