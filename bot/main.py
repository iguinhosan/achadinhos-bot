"""Uma rodada do robô: escolhe os nichos, busca, pontua e posta no grupo.

Uso:
  python -m bot.main            # posta de verdade (se o WhatsApp estiver configurado)
  python -m bot.main --dry-run  # só mostra as mensagens, não envia
  python -m bot.main --groups   # lista os grupos do WhatsApp (uazapi ou Z-API) para achar o WHATSAPP_GROUP_ID
"""
import argparse
import json
import random
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import config, message, scoring, sender
from .providers import aliexpress, planilha, shopee

STATE_FILE = Path(__file__).resolve().parent.parent / "state" / "posted.json"
BRT = timezone(timedelta(hours=-3))

PROVIDERS = [
    # (módulo, chave de palavras-chave no config)
    (shopee, "kw"),
    (aliexpress, "kw_en"),
]


def load_state() -> dict:
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text())
    return {"posted": []}


def save_state(state: dict) -> None:
    cutoff = (datetime.now(BRT) - timedelta(days=config.NO_REPEAT_DAYS)).isoformat()
    state["posted"] = [p for p in state["posted"] if p["at"] >= cutoff]
    STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=1) + "\n")


def round_key(now: datetime) -> str:
    return f"{now.hour:02d}:{'00' if now.minute < 30 else '30'}"


def niches_for_round(now: datetime) -> list:
    """Nichos da rodada deste horário (config.ROUND_PLAN, de 30 em 30 min). Cada "*" pega o
    próximo nicho do rodízio dos que não têm vaga fixa, continuando de onde parou no dia."""
    by_id = {n["id"]: n for n in config.NICHES}
    key = round_key(now)
    plan = config.ROUND_PLAN.get(key, config.DEFAULT_ROUND)
    fixed_ids = {i for slots in config.ROUND_PLAN.values() for i in slots if i != "*"}
    alt = set(getattr(config, "ROTATION_EVERY_OTHER_DAY", []))
    active = set(getattr(config, "ACTIVE_NICHES", [n["id"] for n in config.NICHES]))
    base = [n for n in config.NICHES
            if n["id"] in active and n["id"] not in fixed_ids and n["id"] not in alt]
    k = now.toordinal() % len(base) if base else 0
    others = base[k:] + base[:k]
    if now.toordinal() % 2 == 0:  # dia par: nichos de dia alternado abrem o rodízio
        others = [n for n in config.NICHES if n["id"] in alt] + others
    # quantos "*" já passaram hoje antes desta hora
    used = sum(slots.count("*") for k, slots in config.ROUND_PLAN.items() if k < key)
    out = []
    for slot in plan:
        if slot == "*":
            if others:
                out.append(others[used % len(others)])
                used += 1
        elif slot in by_id:
            out.append(by_id[slot])
    return out


def is_blocked(offer) -> bool:
    import unicodedata
    t = unicodedata.normalize("NFKD", (offer.title or "").lower()).encode("ascii", "ignore").decode()
    return any(w in t for w in getattr(config, "BLOCKED_WORDS", []))


def find_offer(niche: dict, posted_keys: set, rng):
    offers = []
    for provider, kw_field in PROVIDERS:
        if not provider.is_configured():
            continue
        if provider is aliexpress and not getattr(config, "USE_ALIEXPRESS_SEARCH", False):
            continue
        keyword = rng.choice(niche[kw_field])
        try:
            found = provider.search(keyword)
            print(f"  {provider.__name__.split('.')[-1]}: '{keyword}' -> {len(found)} produtos")
            offers += found
        except Exception as e:  # uma plataforma fora do ar não derruba a rodada
            print(f"  ! erro em {provider.__name__}: {e}", file=sys.stderr)
    for o in offers:
        o.niche = niche["id"]
    garimpo = []
    if planilha.is_configured():
        try:
            garimpo = [o for o in planilha.for_niche(niche["id"]) if o.key not in posted_keys]
            print(f"  planilha do garimpo: {len(garimpo)} produtos novos")
        except Exception as e:
            print(f"  ! erro ao ler a planilha: {e}", file=sys.stderr)
    if not garimpo and not offers and planilha.is_configured():
        # nicho sem produto novo na planilha: usa o melhor de outro nicho ativo
        try:
            active = set(getattr(config, "ACTIVE_NICHES", []))
            garimpo = [o for o in planilha.load()
                       if o.key not in posted_keys and (not active or o.niche in active)]
            print(f"  sem produto do nicho; reserva de outros nichos: {len(garimpo)}")
        except Exception as e:
            print(f"  ! erro ao ler a planilha: {e}", file=sys.stderr)
    offers = [o for o in offers if not is_blocked(o)]
    garimpo = [o for o in garimpo if not is_blocked(o)]
    # Produto garimpado já foi escolhido a dedo: não passa pelo filtro de palavra do nicho.
    chosen = scoring.best(offers + garimpo, posted_keys, niche,
                          skip_match={o.key for o in garimpo})
    if not chosen and offers:
        reasons = {}
        for o in offers:
            r = scoring.rejection_reason(o, posted_keys, niche)
            reasons[r] = reasons.get(r, 0) + 1
        sample = offers[0]
        print(f"  motivos: {reasons}")
        print(f"  exemplo: preço={sample.price} comissão={sample.commission_rate} "
              f"vendas={sample.sales} img={'ok' if sample.image_url else 'vazio'}")
    return chosen


def run(dry_run: bool) -> int:
    rng = random.Random()
    now = datetime.now(BRT)
    if not any(p.is_configured() for p, _ in PROVIDERS) and not planilha.is_configured():
        print("Nenhuma plataforma configurada (faltam as chaves da Shopee/AliExpress ou a planilha).")
        return 1
    send = not dry_run and sender.is_configured()
    if not dry_run and not send:
        print("WhatsApp (uazapi/Z-API) não configurado: rodando em modo de teste, sem enviar.")

    state = load_state()
    posted_keys = {p["key"] for p in state["posted"]}
    sent = 0
    for i, niche in enumerate(niches_for_round(now)):
        print(f"\n== {niche['name']} ==")
        offer = find_offer(niche, posted_keys, rng)
        if not offer:
            print("  nenhum produto elegível")
            continue
        posted_keys.add(offer.key)  # casa aparece 2x na rodada: não repetir o mesmo produto
        if offer.platform == "aliexpress":
            offer.link = aliexpress.shorten(offer)
        niche = next((n for n in config.NICHES if n["id"] == offer.niche), niche)
        caption = message.build(offer, niche, rng)
        print(f"  escolhido: {offer.key} nota={offer.score} vendas={offer.sales} "
              f"comissão={offer.commission_rate:.0%}\n")
        print(caption)
        if send:
            if sent:
                time.sleep(rng.randint(*config.DELAY_BETWEEN_POSTS))
            try:
                sender.send_image(offer.image_url, caption)
            except Exception as e:  # um produto com problema não derruba a rodada
                print(f"  ! falhou o envio: {e}", file=sys.stderr)
                continue
            state["posted"].append({"key": offer.key, "niche": niche["id"], "at": now.isoformat(),
                                    "title": offer.title[:80], "score": offer.score})
            sent += 1
            save_state(state)
    if send:
        save_state(state)
    print(f"\nRodada concluída: {sent} mensagens enviadas.")
    return 0


def run_one_per_platform(dry_run: bool, only=None) -> int:
    """Teste: 1 produto de cada plataforma (AliExpress pela API + cada plataforma da planilha)."""
    rng = random.Random()
    now = datetime.now(BRT)
    send = not dry_run and sender.is_configured()
    state = load_state()
    posted_keys = {p["key"] for p in state["posted"]}
    niches = {n["id"]: n for n in config.NICHES}
    picks = []
    want = lambda p: not only or p in only
    if aliexpress.is_configured() and want("aliexpress"):
        for niche in niches_for_round(now):
            try:
                found = aliexpress.search(rng.choice(niche["kw_en"]))
            except Exception as e:
                print(f"  ! erro no AliExpress: {e}", file=sys.stderr)
                break
            for o in found:
                o.niche = niche["id"]
            offer = scoring.best(found, posted_keys, niche)
            if offer:
                offer.link = aliexpress.shorten(offer)
                picks.append((offer, niche))
                break
    if planilha.is_configured():
        by_platform = {}
        for o in planilha.load():
            by_platform.setdefault(o.platform, []).append(o)
        for platform, offers in by_platform.items():
            if not want(platform):
                continue
            offer = scoring.best(offers, posted_keys)
            if offer:
                picks.append((offer, niches.get(offer.niche, config.NICHES[0])))
    sent = 0
    for offer, niche in picks:
        caption = message.build(offer, niche, rng)
        print(f"\n== {offer.platform} ({niche['name']}) ==\n{caption}")
        if dry_run:
            try:
                print(f"  foto: baixou {len(sender.download_base64(offer.image_url))} bytes (base64)")
            except Exception as e:
                print(f"  foto: falhou o download ({e})")
        if send:
            if sent:
                time.sleep(rng.randint(30, 60))
            try:
                sender.send_image(offer.image_url, caption)
            except Exception as e:
                print(f"  ! falhou o envio: {e}", file=sys.stderr)
                continue
            state["posted"].append({"key": offer.key, "niche": niche["id"], "at": now.isoformat(),
                                    "title": offer.title[:80], "score": offer.score})
            sent += 1
            save_state(state)
    print(f"\nTeste concluído: {sent} mensagens enviadas de {len(picks)} escolhidas.")
    return 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--groups", action="store_true")
    parser.add_argument("--one-per-platform", action="store_true")
    parser.add_argument("--platforms", default="", help="ex.: mercadolivre,magalu")
    parser.add_argument("--testar-foto", default="", help="só testa se o robô consegue baixar esta foto")
    args = parser.parse_args()
    if args.testar_foto:
        for url in args.testar_foto.split():
            try:
                print(f"OK {len(sender.download_base64(url))} bytes: {url}")
            except Exception as e:
                print(f"FALHOU ({e}): {url}")
        return 0
    if args.one_per_platform:
        only = {p.strip() for p in args.platforms.split(",") if p.strip()}
        return run_one_per_platform(args.dry_run, only)
    if args.groups:
        for g in sender.list_groups():
            print(f"{g.get('phone')}  {g.get('name')}")
        return 0
    return run(args.dry_run)


if __name__ == "__main__":
    sys.exit(main())
