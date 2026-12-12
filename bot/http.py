import json
import urllib.error
import urllib.request


def request_json(url, data=None, headers=None, method=None, timeout=30):
    """Faz uma requisição HTTP e devolve o JSON da resposta."""
    if isinstance(data, (dict, list)):
        data = json.dumps(data).encode()
    elif isinstance(data, str):
        data = data.encode()
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")[:500]
        raise RuntimeError(f"HTTP {e.code} em {url.split('?')[0]}: {body}") from e
