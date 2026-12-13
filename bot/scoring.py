"""Nota de cada produto: o quão "quente" ele está × a comissão que paga."""
import math

from . import config


def score(offer) -> float:
    """Vendas em escala logarítmica (para um campeão de vendas não esmagar tudo),
    multiplicadas pela comissão, com um bônus pequeno para desconto alto."""
    hot = math.log10(1 + max(offer.sales, 0))
    discount_bonus = 1 + min(offer.discount_pct, 70) / 200  # até +35%
    return round(hot * offer.commission_rate * discount_bonus * 100, 4)


def eligible(offer, posted_keys) -> bool:
    return (
        offer.key not in posted_keys
        and offer.title
        and offer.link
        and offer.image_url
        and offer.commission_rate >= config.MIN_COMMISSION
        and config.MIN_PRICE <= offer.price <= config.MAX_PRICE
    )


def rejection_reason(offer, posted_keys) -> str:
    if offer.key in posted_keys:
        return "já postado"
    if not (offer.title and offer.link and offer.image_url):
        return "sem título/link/imagem"
    if offer.commission_rate < config.MIN_COMMISSION:
        return "comissão baixa"
    if not config.MIN_PRICE <= offer.price <= config.MAX_PRICE:
        return "preço fora da faixa"
    return ""


def best(offers, posted_keys):
    candidates = [o for o in offers if eligible(o, posted_keys)]
    for o in candidates:
        o.score = score(o)
    return max(candidates, key=lambda o: o.score, default=None)
