"""AliExpress Affiliate API (aliexpress.affiliate.hotproduct.query).

Credenciais: portals.aliexpress.com > App Key, App Secret e Tracking ID.
"""
import hashlib
import os
import time
import urllib.parse

from ..http import request_json
from ..models import Offer

URL = "https://api-sg.aliexpress.com/sync"
METHOD = "aliexpress.affiliate.hotproduct.query"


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
        commission_rate=_float(p.get("hot_product_commission_rate") or p.get("commission_rate")) / 100,
        sales=int(p.get("lastest_volume") or 0),
        image_url=p.get("product_main_image_url", ""),
        link=p.get("promotion_link", ""),
    )


def search(keyword: str, limit: int = 20) -> list:
    params = {
        "app_key": os.environ["ALIEXPRESS_APP_KEY"],
        "method": METHOD,
        "sign_method": "md5",
        "format": "json",
        "v": "2.0",
        "timestamp": str(int(time.time() * 1000)),
        "keywords": keyword,
        "page_no": "1",
        "page_size": str(limit),
        "sort": "LAST_VOLUME_DESC",
        "target_currency": "BRL",
        "target_language": "PT",
        "ship_to_country": "BR",
        "tracking_id": os.environ["ALIEXPRESS_TRACKING_ID"],
    }
    params["sign"] = sign(os.environ["ALIEXPRESS_SECRET"], params)
    data = request_json(
        URL,
        data=urllib.parse.urlencode(params),
        headers={"Content-Type": "application/x-www-form-urlencoded;charset=utf-8"},
        method="POST",
    )
    if "error_response" in data:
        raise RuntimeError(f"AliExpress: {data['error_response']}")
    result = data["aliexpress_affiliate_hotproduct_query_response"]["resp_result"]
    if str(result.get("resp_code")) != "200":
        raise RuntimeError(f"AliExpress: {result.get('resp_msg')}")
    products = (result.get("result") or {}).get("products", {}).get("product", [])
    return [parse_product(p) for p in products if p.get("promotion_link")]
