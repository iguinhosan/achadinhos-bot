"""Produtos do "garimpo": linhas de uma planilha do Google Sheets.

O garimpo (feito pelo Claude no Chrome do Igor) grava cada produto numa linha, com o
link de afiliado já pronto. A planilha fica com "qualquer pessoa com o link pode ver",
e o robô lê a versão CSV dela, sem senha.

Colunas: data, plataforma, nicho, titulo, preco_de, preco_por, comissao, vendas, foto, link, cupom
"""
import csv
import io
import os
import re
import urllib.request

from ..models import Offer

_cache = None


def sheet_id() -> str:
    return os.environ.get("GARIMPO_SHEET_ID", "").strip()


def is_configured() -> bool:
    return bool(sheet_id())


def parse_money(text) -> float:
    """'R$ 1.234,56' / '1234,56' / '17.53' -> float."""
    s = re.sub(r"[^\d,.]", "", str(text or ""))
    if not s:
        return 0.0
    if "," in s:
        s = s.replace(".", "").replace(",", ".")
    elif s.count(".") > 1 or re.search(r"\.\d{3}$", s):
        s = s.replace(".", "")
    try:
        return float(s)
    except ValueError:
        return 0.0


def parse_sales(text) -> int:
    """'10mil+ vendas/mês' -> 10000, '+1000 vendidos' -> 1000, '2,5mil' -> 2500, '66' -> 66."""
    t = str(text or "").lower().replace(" ", "")
    m = re.search(r"(\d+(?:[.,]\d+)?)(mil|k|mi)?", t)
    if not m:
        return 0
    n = float(m.group(1).replace(",", ".")) if m.group(2) else float(m.group(1).replace(".", "").replace(",", ""))
    mult = {"mil": 1_000, "k": 1_000, "mi": 1_000_000}.get(m.group(2) or "", 1)
    return int(n * mult)


def parse_commission(text) -> float:
    """'13' / '13%' / '0,13' -> 0.13."""
    v = parse_money(text)
    return v / 100 if v > 1 else v


def _norm_key(k) -> str:
    """'Comissão %' -> 'comissao': ignora acento, maiúscula, espaço e símbolos no cabeçalho."""
    import unicodedata
    k = unicodedata.normalize("NFKD", str(k or "")).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z_]", "", k.lower())


def parse_row(row: dict):
    row = {_norm_key(k): v for k, v in row.items()}
    get = lambda k: (row.get(k) or "").strip()
    link = get("link")
    if not link.startswith("http"):
        return None
    price = parse_money(get("preco_por"))
    original = parse_money(get("preco_de")) or None
    return Offer(
        platform=get("plataforma").lower() or "garimpo",
        product_id=link,
        title=get("titulo"),
        price=price,
        original_price=original if original and original > price else None,
        commission_rate=parse_commission(get("comissao")),
        sales=parse_sales(get("vendas")),
        image_url=get("foto"),
        link=link,
        coupon=get("cupom") or None,
        niche=get("nicho").lower(),
    )


def parse_csv(text: str) -> list:
    rows = csv.DictReader(io.StringIO(text))
    offers = []
    for row in rows:
        row = {(k or "").strip().lower(): v for k, v in row.items()}
        o = parse_row(row)
        if o:
            offers.append(o)
    return offers


def load() -> list:
    global _cache
    if _cache is None:
        url = f"https://docs.google.com/spreadsheets/d/{sheet_id()}/export?format=csv"
        with urllib.request.urlopen(url, timeout=30) as resp:
            _cache = parse_csv(resp.read().decode("utf-8"))
    return _cache


def for_niche(niche_id: str) -> list:
    return [o for o in load() if o.niche == niche_id]
