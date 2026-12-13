"""One-request Groq connectivity check. Does not generate or publish articles."""
import json
import os

import requests

from .agent import read


def main():
    if os.getenv('GROQ_FREE_TIER_CONFIRMED') != 'true':
        raise SystemExit('GROQ_FREE_TIER_CONFIRMED debe ser true para esta comprobación')
    api_key = os.getenv('GROQ_API_KEY')
    if not api_key:
        raise SystemExit('Falta el secreto GROQ_API_KEY')
    model = read('config.json').get('fallback_model')
    if not model:
        raise SystemExit('No hay modelo Groq configurado')
    try:
        response = requests.post(
            'https://api.groq.com/openai/v1/chat/completions',
            timeout=30,
            headers={'Authorization': 'Bearer ' + api_key},
            json={
                'model': model,
                'messages': [{'role': 'user', 'content': 'Responde solo con el objeto JSON {"ok":true}.'}],
                'response_format': {'type': 'json_object'},
                'max_tokens': 32,
                'temperature': 0,
            },
        )
    except requests.RequestException:
        raise SystemExit('No se pudo conectar con Groq; se omitieron detalles sensibles')
    if not response.ok:
        raise SystemExit('Groq rechazó la comprobación (HTTP ' + str(response.status_code) + ')')
    try:
        content = response.json()['choices'][0]['message']['content']
        result = json.loads(content)
    except (ValueError, KeyError, IndexError, TypeError):
        raise SystemExit('Groq respondió, pero el formato JSON no fue válido')
    if not isinstance(result, dict) or result.get('ok') is not True:
        raise SystemExit('Groq respondió, pero no pasó la comprobación de contenido')
    print('Groq conectado; modelo ' + model + ' devolvió JSON válido en una solicitud.')


if __name__ == '__main__':
    main()
