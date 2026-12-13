"""Nota de cada produto: o quão "quente" ele está × a comissão que paga."""
import math
import unicodedata

from . import config


def score(offer) -> float:
    """Vendas em escala logarítmica (para um campeão de vendas não esmagar tudo),
    multiplicadas pela comissão, com um bônus pequeno para desconto alto."""
    hot = math.log10(1 + max(offer.sales, 0))
    discount_bonus = 1 + min(offer.discount_pct, 70) / 200  # até +35%
    return round(hot * offer.commission_rate * discount_bonus * 100, 4)


def eligible(offer, posted_keys, niche=None) -> bool:
    return rejection_reason(offer, posted_keys, niche) == ""


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKD", text.lower())
    return "".join(c for c in text if not unicodedata.combining(c))


def matches_niche(offer, niche) -> bool:
    words = (niche or {}).get("match")
    if not words:
        return True
    title = normalize(offer.title)
    return any(w in title for w in words)


def rejection_reason(offer, posted_keys, niche=None) -> str:
    if offer.key in posted_keys:
        return "já postado"
    if not (offer.title and offer.link and offer.image_url):
        return "sem título/link/imagem"
    if offer.commission_rate < config.MIN_COMMISSION:
        return "comissão baixa"
    if not config.MIN_PRICE <= offer.price <= config.MAX_PRICE:
        return "preço fora da faixa"
    if not matches_niche(offer, niche):
        return "fora do nicho"
    return ""


def best(offers, posted_keys, niche=None, skip_match=frozenset()):
    candidates = [o for o in offers
                  if eligible(o, posted_keys, None if o.key in skip_match else niche)]
    for o in candidates:
        o.score = score(o)
    return max(candidates, key=lambda o: o.score, default=None)
