"""Utilitaires HTTP sans dépendance supplémentaire."""
import json
from urllib.error import HTTPError
from urllib.request import urlopen


def get(url):
    try:
        with urlopen(url, timeout=5) as response:
            return response.status, response.read().decode(), response.headers.get('Content-Type', '')
    except HTTPError as error:
        return error.code, error.read().decode(), error.headers.get('Content-Type', '')


def get_json(url):
    status, body, _ = get(url)
    if status != 200:
        raise RuntimeError(f"HTTP {status}: {url}: {body[:200]}")
    return json.loads(body)
