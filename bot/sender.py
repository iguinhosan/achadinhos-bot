"""Envio para o grupo de WhatsApp. Usa a uazapi (já conectada ao WhatsApp da Ana) ou a Z-API.

uazapi (preferida) — secrets:
  UAZAPI_URL    endereço do servidor da instância, ex.: https://suaempresa.uazapi.com
  UAZAPI_TOKEN  token da instância da Ana
Z-API (alternativa) — secrets: ZAPI_INSTANCE_ID, ZAPI_TOKEN, ZAPI_CLIENT_TOKEN

Nos dois casos: WHATSAPP_GROUP_ID = id do grupo
  (uazapi: termina em @g.us, ex.: 120363000000000000@g.us; Z-API: 120363000000000000-group)
"""
import os

from .http import request_json

ZAPI_BASE = "https://api.z-api.io/instances/{instance}/token/{token}"


def provider() -> str:
    if os.getenv("UAZAPI_URL") and os.getenv("UAZAPI_TOKEN"):
        return "uazapi"
    if os.getenv("ZAPI_INSTANCE_ID") and os.getenv("ZAPI_TOKEN"):
        return "zapi"
    return ""


def can_list_groups() -> bool:
    return bool(provider())


def is_configured() -> bool:
    return bool(provider() and os.getenv("WHATSAPP_GROUP_ID"))


# ---------- uazapi ----------
def _uaz(path: str) -> str:
    return os.environ["UAZAPI_URL"].strip().rstrip("/") + path


def _uaz_headers() -> dict:
    return {"Content-Type": "application/json", "Accept": "application/json",
            "token": os.environ["UAZAPI_TOKEN"].strip()}


def group_jid(raw: str) -> str:
    raw = raw.strip()
    if raw.endswith("-group"):
        raw = raw[: -len("-group")]
    return raw if "@" in raw else raw + "@g.us"


# ---------- Z-API ----------
def _zapi_base() -> str:
    return ZAPI_BASE.format(instance=os.environ["ZAPI_INSTANCE_ID"], token=os.environ["ZAPI_TOKEN"])


def _zapi_headers() -> dict:
    headers = {"Content-Type": "application/json"}
    if os.getenv("ZAPI_CLIENT_TOKEN"):
        headers["Client-Token"] = os.environ["ZAPI_CLIENT_TOKEN"]
    return headers


UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")


def download_base64(url: str) -> str:
    """Baixa a foto aqui no robô (alguns sites bloqueiam o servidor do WhatsApp) e devolve em base64."""
    import base64
    import urllib.request
    headers = {"User-Agent": UA, "Accept": "image/avif,image/webp,image/*,*/*;q=0.8",
               "Accept-Language": "pt-BR,pt;q=0.9"}
    if "mlstatic.com" in url:
        headers["Referer"] = "https://www.mercadolivre.com.br/"
    elif "mlcdn.com.br" in url:
        headers["Referer"] = "https://www.magazineluiza.com.br/"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return base64.b64encode(resp.read()).decode()


def send_image(image_url: str, caption: str) -> dict:
    group = os.environ["WHATSAPP_GROUP_ID"]
    if provider() == "uazapi":
        number = group_jid(group)
        body = {"number": number, "type": "image", "file": image_url, "text": caption}
        try:
            return request_json(_uaz("/send/media"), data=body, headers=_uaz_headers(), method="POST")
        except RuntimeError as e:
            print(f"  ! foto por link falhou ({e}); tentando enviar a foto baixada")
        try:
            body["file"] = download_base64(image_url)
            return request_json(_uaz("/send/media"), data=body, headers=_uaz_headers(), method="POST")
        except Exception as e:
            print(f"  ! foto baixada falhou ({e}); enviando só o texto")
        body = {"number": number, "text": caption, "linkPreview": True}
        return request_json(_uaz("/send/text"), data=body, headers=_uaz_headers(), method="POST")
    body = {"phone": group, "image": image_url, "caption": caption}
    return request_json(f"{_zapi_base()}/send-image", data=body, headers=_zapi_headers(), method="POST")


def list_groups() -> list:
    """Lista os grupos do WhatsApp conectado como [{'phone': id, 'name': nome}]."""
    if provider() == "uazapi":
        data = request_json(_uaz("/group/list?force=true&noparticipants=true"),
                            headers=_uaz_headers(), method="GET")
        groups = data.get("groups", data) if isinstance(data, dict) else data
        out = []
        for g in groups or []:
            jid = g.get("JID") or g.get("jid") or g.get("id") or ""
            name = g.get("Name") or g.get("name") or g.get("subject") or ""
            out.append({"phone": jid, "name": name})
        return out
    chats = request_json(f"{_zapi_base()}/chats?page=1&pageSize=200", headers=_zapi_headers(), method="GET")
    return [c for c in chats if c.get("isGroup")]
