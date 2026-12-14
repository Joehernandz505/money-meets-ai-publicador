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
        catalog = requests.get(
            'https://api.groq.com/openai/v1/models',
            timeout=30,
            headers={'Authorization': 'Bearer ' + api_key},
        )
    except requests.RequestException:
        raise SystemExit('No se pudo consultar el catálogo de Groq; se omitieron detalles sensibles')
    if not catalog.ok:
        raise SystemExit('Groq rechazó la consulta del catálogo (HTTP ' + str(catalog.status_code) + ')')
    try:
        models = {item['id'] for item in catalog.json().get('data', []) if isinstance(item.get('id'), str)}
    except (ValueError, TypeError):
        raise SystemExit('El catálogo de Groq devolvió un formato no válido')
    if model not in models:
        suggestions = sorted(
            model_id for model_id in models
            if any(name in model_id.lower() for name in ('llama', 'gpt-oss', 'qwen'))
        )
        raise SystemExit(
            'El modelo configurado no está en el catálogo actual. Opciones de texto: '
            + (', '.join(suggestions) if suggestions else 'ninguna disponible')
        )
    try:
        response = requests.post(
            'https://api.groq.com/openai/v1/chat/completions',
            timeout=30,
            headers={'Authorization': 'Bearer ' + api_key},
            json={
                'model': model,
                'messages': [{'role': 'user', 'content':
                    'Return exactly this JSON object and nothing else: {"ok": true}'}],
                'response_format': {'type': 'json_object'},
                'temperature': 0,
                'max_completion_tokens': 512,
            },
        )
    except requests.RequestException:
        raise SystemExit('No se pudo conectar con Groq; se omitieron detalles sensibles')
    if not response.ok:
        try:
            error = response.json().get('error', {}).get('message', '')
        except (ValueError, AttributeError):
            error = ''
        safe_error = str(error).replace(api_key, '[redacted]').replace('\n', ' ')[:300]
        detail = ': ' + safe_error if safe_error else ''
        raise SystemExit('Groq rechazó la comprobación (HTTP ' + str(response.status_code) + ')' + detail)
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
