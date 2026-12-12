"""Monta a legenda no padrão do grupo:

GELA TUDO

❄️ *Nome do produto*

🔥 ~DE 2.812~ | POR *1.691*
🎟️ CUPOM: *XXXX*

🔗 https://link
"""
import random


def brl(value: float) -> str:
    """1691.9 -> '1.691,90' ; 1691.0 -> '1.691'"""
    total = round(value * 100)
    inteiro = f"{total // 100:,}".replace(",", ".")
    centavos = total % 100
    return inteiro if centavos == 0 else f"{inteiro},{centavos:02d}"


def short_title(title: str, max_len: int = 90) -> str:
    title = " ".join(title.split())
    if len(title) <= max_len:
        return title
    return title[:max_len].rsplit(" ", 1)[0] + "…"


def build(offer, niche: dict, rng=random) -> str:
    lines = [rng.choice(niche["hooks"]), "", f"{niche['emoji']} *{short_title(offer.title)}*", ""]
    if offer.original_price and offer.original_price > offer.price:
        lines.append(f"🔥 ~DE {brl(offer.original_price)}~ | POR *{brl(offer.price)}*")
    else:
        lines.append(f"🔥 POR *{brl(offer.price)}*")
    if offer.coupon:
        lines.append(f"🎟️ CUPOM: *{offer.coupon}*")
    lines += ["", f"🔗 {offer.link}"]
    return "\n".join(lines)
