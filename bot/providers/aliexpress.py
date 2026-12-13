"""AliExpress Affiliate API.

Usa aliexpress.affiliate.hotproduct.query (grupo "Advanced API", precisa ser solicitado)
e, se o app ainda não tiver essa permissão, cai para aliexpress.affiliate.product.query
(grupo padrão), ordenado pelos mais vendidos.

Credenciais: portals.aliexpress.com > App Key, App Secret e Tracking ID.
"""
import hashlib
import os
import time
import urllib.parse

from ..http import request_json
from ..models import Offer

URL = "https://api-sg.aliexpress.com/sync"
HOT_METHOD = "aliexpress.affiliate.hotproduct.query"
STANDARD_METHOD = "aliexpress.affiliate.product.query"
_hot_allowed = True  # vira False na primeira recusa por permissão


def sign(secret: str, params: dict) -> str:
    base = secret + "".join(f"{k}{params[k]}" for k in sorted(params)) + secret
    return hashlib.md5(base.encode()).hexdigest().upper()


def is_configured() -> bool:
    return all(os.getenv(k) for k in ("ALIEXPRESS_APP_KEY", "ALIEXPRESS_SECRET", "ALIEXPRESS_TRACKING_ID"))


def _float(value) -> float:
    try:
        return float(str(value).replace("%", "").replace(",", "."))
    except (TypeError, ValueError):
        return 0.0


def parse_product(p: dict) -> Offer:
    price = _float(p.get("target_sale_price") or p.get("sale_price"))
    original = _float(p.get("target_original_price") or p.get("original_price")) or None
    return Offer(
        platform="aliexpress",
        product_id=str(p["product_id"]),
        title=(p.get("product_title") or "").strip(),
        price=price,
        original_price=original if original and original > price else None,
        # hot_product_commission_rate vem "0.0%" quando o produto não está em campanha
        commission_rate=max(_float(p.get("hot_product_commission_rate")), _float(p.get("commission_rate"))) / 100,
        sales=int(p.get("lastest_volume") or 0),
        image_url=p.get("product_main_image_url", ""),
        link=p.get("promotion_link", ""),
        source_url=p.get("product_detail_url", ""),
    )


class PermissionError_(RuntimeError):
    pass


def search(keyword: str, limit: int = 40) -> list:
    global _hot_allowed
    if _hot_allowed:
        try:
            return _query(HOT_METHOD, keyword, limit)
        except PermissionError_:
            _hot_allowed = False
            print("  (AliExpress: sem permissão de hot products, usando a busca padrão)")
    return _query(STANDARD_METHOD, keyword, limit)


def _call(method: str, extra: dict) -> dict:
    params = {
        "app_key": os.environ["ALIEXPRESS_APP_KEY"],
        "method": method,
        "sign_method": "md5",
        "format": "json",
        "v": "2.0",
        "timestamp": str(int(time.time() * 1000)),
        **extra,
    }
    params["sign"] = sign(os.environ["ALIEXPRESS_SECRET"], params)
    return request_json(
        URL,
        data=urllib.parse.urlencode(params),
        headers={"Content-Type": "application/x-www-form-urlencoded;charset=utf-8"},
        method="POST",
    )


def shorten(offer) -> str:
    """Troca o link de afiliado gigante por um link curto (s.click.aliexpress.com/e/...)."""
    if not offer.source_url:
        return offer.link
    try:
        data = _call("aliexpress.affiliate.link.generate", {
            "promotion_link_type": "0",
            "source_values": offer.source_url,
            "tracking_id": os.environ["ALIEXPRESS_TRACKING_ID"],
        })
        links = (data["aliexpress_affiliate_link_generate_response"]["resp_result"]["result"]
                 ["promotion_links"]["promotion_link"])
        return links[0].get("promotion_link") or offer.link
    except Exception as e:
        print(f"  (link curto falhou, usando o link longo: {e})")
        return offer.link


def _query(method: str, keyword: str, limit: int) -> list:
    data = _call(method, {
        "keywords": keyword,
        "page_no": "1",
        "page_size": str(limit),
        "sort": "LAST_VOLUME_DESC",
        "target_currency": "BRL",
        "target_language": "PT",
        "ship_to_country": "BR",
        "tracking_id": os.environ["ALIEXPRESS_TRACKING_ID"],
    })
    if "error_response" in data:
        err = data["error_response"]
        if err.get("code") == "InsufficientPermission":
            raise PermissionError_(err.get("msg"))
        raise RuntimeError(f"AliExpress: {err}")
    response_key = method.replace(".", "_") + "_response"
    result = data[response_key]["resp_result"]
    if str(result.get("resp_code")) != "200":
        raise RuntimeError(f"AliExpress: {result.get('resp_msg')}")
    products = (result.get("result") or {}).get("products", {}).get("product", [])
    if products and os.getenv("DEBUG_RAW"):
        print("  raw:", {k: v for k, v in products[0].items() if "url" not in k and "link" not in k})
    return [parse_product(p) for p in products if p.get("promotion_link")]
