"""Source-owned citation pointers: models select IDs; Python supplies literal text."""
from copy import deepcopy
import hashlib
import json
import re

VERSION = 'historical-source-aware-original-content-v3'


class GroundingError(ValueError):
    pass


def catalog(sources):
    result = {}
    for source in sources:
        text, url = source['text'], source['url']
        if not isinstance(text, str) or len(text.strip()) < 15:
            raise GroundingError('Fuente sin texto citable')
        digest = hashlib.sha256((url + '\n' + text).encode()).hexdigest()[:12]
        start = 0
        while start < len(text):
            end = min(start + 1000, len(text))
            if end < len(text):
                # Keep sentences together when possible. Offsets always refer to
                # the ORIGINAL string, including nonbreaking spaces and Unicode.
                boundaries = list(re.finditer(r'[.!?]\s+', text[start:end]))
                if boundaries and boundaries[-1].end() >= 400:
                    end = start + boundaries[-1].end()
                else:
                    space = text.rfind(' ', start + 400, end)
                    if space >= 0:
                        end = space + 1
            if len(text) - end < 60:
                end = len(text)
            key = f'e-{digest}-{start}'
            result[key] = {'id': key, 'source_url': url, 'start': start,
                           'end': end, 'quote': text[start:end]}
            start = end
    if not result:
        raise GroundingError('No hay fragmentos verificados')
    return result


def generation_schema(base, evidence, related_urls=None):
    schema = deepcopy(base)
    schema['properties']['blocked']['enum'] = ['']
    schema['properties']['sections'].update(minItems=5, maxItems=6)
    schema['properties']['related_urls'].update(minItems=2, maxItems=2)
    if related_urls is not None:
        allowed = sorted({url for url in related_urls if isinstance(url, str) and url.startswith('https://')})
        if len(allowed) < 2:
            raise GroundingError('Faltan dos enlaces existentes para lecturas relacionadas')
        # Long URL enums multiply the provider's constrained-decoding states.
        # Short pointers preserve the closed set without URL-shaped generation.
        schema['properties']['related_urls']['items'] = {'type': 'string',
            'enum': list(link_catalog(allowed))}
    schema['properties']['claims']['minItems'] = 3
    schema['properties']['claims']['items'] = {
        'type': 'object', 'properties': {
            'claim': {'type': 'string', 'description': 'Una afirmación factual concreta en español.'},
            'evidence_id': {'type': 'string', 'enum': list(evidence),
                            'description': 'ID del fragmento que respalda TODA la afirmación.'}},
        'required': ['claim', 'evidence_id'], 'additionalProperties': False}
    # A refusal must remain possible without manufacturing five empty sections.
    # Keep the union nested: this is the documented Gemini conditional shape.
    blocked = {'type': 'object', 'properties': {'blocked': {'type': 'string'}},
               'required': ['blocked'], 'additionalProperties': False}
    return {'type': 'object', 'properties': {'result': {'anyOf': [schema, blocked]}},
            'required': ['result'], 'additionalProperties': False}


def link_catalog(urls):
    return {f'r{i}': url for i, url in enumerate(sorted({u for u in urls
            if isinstance(u, str) and u.startswith('https://')}))}


def bind_links(article, links):
    if article.get('blocked'):
        return
    values = article.get('related_urls')
    if not isinstance(values, list) or len(values) != 2:
        raise GroundingError('Se requieren dos referencias de lecturas relacionadas')
    resolved = [links.get(value, value) for value in values]
    if len(set(resolved)) != 2 or any(url not in links.values() for url in resolved):
        raise GroundingError('Referencia relacionada desconocida o repetida')
    article['related_urls'] = resolved


def bind(article, sources):
    """Never guess a pointer or substitute an unrelated quote for a failed one."""
    evidence = catalog(sources)
    claims = article.get('claims', [])
    if not isinstance(claims, list):
        raise GroundingError('claims debe ser una lista')
    for index, claim in enumerate(claims):
        if not isinstance(claim, dict) or not isinstance(claim.get('claim'), str) or not claim['claim'].strip():
            raise GroundingError(f'Afirmación {index} sin texto')
        pointer = claim.get('evidence_id')
        if pointer not in evidence:
            raise GroundingError(f'Afirmación {index}: identificador de evidencia desconocido')
        item = evidence[pointer]
        # Existing hydrated records must match, not silently acquire new evidence.
        for key in ('source_url', 'quote'):
            if key in claim and claim[key] != item[key]:
                raise GroundingError(f'Afirmación {index}: evidencia guardada alterada')
            claim[key] = item[key]
        claim['source_start'], claim['source_end'] = item['start'], item['end']
    return article


REVIEW_SCHEMA = {
    'type': 'object', 'properties': {
        'approved': {'type': 'boolean'}, 'coverage_complete': {'type': 'boolean'},
        'title_in_spanish': {'type': 'boolean'},
        'issues': {'type': 'array', 'items': {'type': 'string'}},
        'claim_checks': {'type': 'array', 'items': {
            'type': 'object', 'properties': {
                'claim_index': {'type': 'integer'}, 'supported': {'type': 'boolean'}},
            'required': ['claim_index', 'supported'], 'additionalProperties': False}}},
    'required': ['approved', 'coverage_complete', 'title_in_spanish', 'issues', 'claim_checks'],
    'additionalProperties': False}


def review_valid(review, article):
    if (not isinstance(review, dict) or review.get('approved') is not True
            or review.get('title_in_spanish') is not True
            or review.get('coverage_complete') is not True or review.get('issues') != []):
        return False
    checks = review.get('claim_checks')
    if not isinstance(checks, list) or len(checks) != len(article['claims']):
        return False
    indices = []
    for check in checks:
        if (not isinstance(check, dict) or type(check.get('claim_index')) is not int
                or check.get('supported') is not True):
            return False
        indices.append(check['claim_index'])
    return sorted(indices) == list(range(len(article['claims'])))


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                     separators=(',', ':')).encode()).hexdigest()
