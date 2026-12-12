"""Shopee Affiliate Open API (GraphQL).

Credenciais: painel de afiliados da Shopee > Open API > App ID e Secret.
"""
import hashlib
import json
import os
import time

from ..http import request_json
from ..models import Offer

URL = "https://open-api.affiliate.shopee.com.br/graphql"

# sortType: 1 relevância, 2 mais vendidos, 3 maior preço, 4 menor preço, 5 maior comissão
SORT_ITEM_SOLD_DESC = 2

QUERY = """query Offers($keyword: String, $sortType: Int, $page: Int, $limit: Int) {
  productOfferV2(keyword: $keyword, sortType: $sortType, page: $page, limit: $limit) {
    nodes {
      itemId productName commissionRate sales priceMin priceMax
      priceDiscountRate imageUrl offerLink ratingStar shopName
    }
  }
}"""


def auth_header(app_id: str, secret: str, payload: str, timestamp: int) -> str:
    signature = hashlib.sha256(f"{app_id}{timestamp}{payload}{secret}".encode()).hexdigest()
    return f"SHA256 Credential={app_id}, Timestamp={timestamp}, Signature={signature}"


def is_configured() -> bool:
    return bool(os.getenv("SHOPEE_APP_ID") and os.getenv("SHOPEE_SECRET"))


def parse_node(node: dict) -> Offer:
    price = float(node.get("priceMin") or 0)
    discount = int(node.get("priceDiscountRate") or 0)
    original = round(price / (1 - discount / 100), 2) if 0 < discount < 100 else None
    return Offer(
        platform="shopee",
        product_id=str(node["itemId"]),
        title=node.get("productName", "").strip(),
        price=price,
        original_price=original,
        commission_rate=float(node.get("commissionRate") or 0),
        sales=int(node.get("sales") or 0),
        image_url=node.get("imageUrl", ""),
        link=node.get("offerLink", ""),
    )


def search(keyword: str, limit: int = 20) -> list:
    app_id, secret = os.environ["SHOPEE_APP_ID"], os.environ["SHOPEE_SECRET"]
    payload = json.dumps(
        {
            "query": QUERY,
            "variables": {"keyword": keyword, "sortType": SORT_ITEM_SOLD_DESC, "page": 1, "limit": limit},
        },
        separators=(",", ":"),
    )
    headers = {
        "Content-Type": "application/json",
        "Authorization": auth_header(app_id, secret, payload, int(time.time())),
    }
    data = request_json(URL, data=payload, headers=headers, method="POST")
    if data.get("errors"):
        raise RuntimeError(f"Shopee: {data['errors']}")
    nodes = data["data"]["productOfferV2"]["nodes"] or []
    return [parse_node(n) for n in nodes if n.get("offerLink")]
