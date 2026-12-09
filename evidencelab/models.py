"""List Gemini model IDs available to the configured key: `python -m evidencelab.models`.

Prints only model IDs and token limits; never prints the key.
"""
import json
import sys
import urllib.error
import urllib.request

from .review import api_key


def main() -> int:
    key = api_key('gemini')
    if not key:
        print('Falta GEMINI_API_KEY en el entorno.', file=sys.stderr)
        return 2
    url, models = 'https://generativelanguage.googleapis.com/v1beta/models?pageSize=200', []
    try:
        request = urllib.request.Request(url, headers={'x-goog-api-key': key})
        with urllib.request.urlopen(request, timeout=30) as response:
            data = json.load(response)
    except urllib.error.HTTPError as exc:
        print(f'API HTTP {exc.code}: revisa que la clave sea válida.', file=sys.stderr)
        return 1
    except urllib.error.URLError:
        print('No se pudo conectar con la API de Gemini.', file=sys.stderr)
        return 1
    for model in data.get('models', []):
        if 'generateContent' in model.get('supportedGenerationMethods', []):
            models.append((model['name'].removeprefix('models/'), model.get('inputTokenLimit'), model.get('outputTokenLimit')))
    for name, limit_in, limit_out in sorted(models):
        print(f'{name}\tentrada={limit_in}\tsalida={limit_out}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
