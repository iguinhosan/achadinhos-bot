"""Envio para o grupo de WhatsApp via Z-API (https://developer.z-api.io).

Secrets: ZAPI_INSTANCE_ID, ZAPI_TOKEN, ZAPI_CLIENT_TOKEN (token de segurança da conta)
e WHATSAPP_GROUP_ID (id do grupo, ex.: 120363000000000000-group).
"""
import os

from .http import request_json

BASE = "https://api.z-api.io/instances/{instance}/token/{token}"


def is_configured() -> bool:
    return all(os.getenv(k) for k in ("ZAPI_INSTANCE_ID", "ZAPI_TOKEN", "WHATSAPP_GROUP_ID"))


def _base() -> str:
    return BASE.format(instance=os.environ["ZAPI_INSTANCE_ID"], token=os.environ["ZAPI_TOKEN"])


def _headers() -> dict:
    headers = {"Content-Type": "application/json"}
    if os.getenv("ZAPI_CLIENT_TOKEN"):
        headers["Client-Token"] = os.environ["ZAPI_CLIENT_TOKEN"]
    return headers


def send_image(image_url: str, caption: str) -> dict:
    body = {"phone": os.environ["WHATSAPP_GROUP_ID"], "image": image_url, "caption": caption}
    return request_json(f"{_base()}/send-image", data=body, headers=_headers(), method="POST")


def list_groups() -> list:
    """Lista os grupos da conta conectada, para descobrir o WHATSAPP_GROUP_ID."""
    chats = request_json(f"{_base()}/chats?page=1&pageSize=200", headers=_headers(), method="GET")
    return [c for c in chats if c.get("isGroup")]
