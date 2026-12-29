"""Robô ligado: fica rodando e posta em cada horário do ROUND_PLAN.

O agendamento do GitHub pula e atrasa rodadas (21/12 não religou de manhã), então cada
execução fica viva até ~5h40 (o limite de um job é 6h), posta sozinha nos horários e, ao
terminar, o workflow religa o robô (passo "Religar o robô"). Assim ele fica ligado direto,
inclusive de madrugada (só espera), e o agendamento vira só reserva.
O último horário postado fica em state/posted.json ("last_slot") para não repetir rodada.
"""
import subprocess
import sys
import time
from datetime import datetime, timedelta

from . import config
from .main import BRT, load_state, round_key, run, save_state

MAX_RUNTIME = timedelta(hours=5, minutes=40)
LATE_AFTER_MIN = 25  # passou disso dentro da meia hora, pula a rodada (a próxima já vem)


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True)


def sync_down():
    git("pull", "--rebase", "--autostash", "-q")


def sync_up(msg: str):
    git("add", "state/posted.json")
    if git("diff", "--cached", "--quiet").returncode == 0:
        return
    git("commit", "-q", "-m", msg)
    for _ in range(4):
        if git("push", "-q").returncode == 0:
            return
        git("pull", "--rebase", "-q")
        time.sleep(5)
    print("! não consegui salvar o histórico no GitHub", file=sys.stderr)


def due_slot(now: datetime, last_slot: str):
    key = round_key(now)
    slot = f"{now.date().isoformat()} {key}"
    if key not in config.ROUND_PLAN or slot == last_slot:
        return None
    if now.minute % 30 >= LATE_AFTER_MIN:
        return None
    return slot


def last_round_today(now: datetime) -> datetime:
    last = max(config.ROUND_PLAN)
    h, m = map(int, last.split(":"))
    return now.replace(hour=h, minute=m, second=0, microsecond=0) + timedelta(minutes=LATE_AFTER_MIN)


def in_hours(now: datetime) -> bool:
    first = min(int(k[:2]) for k in config.ROUND_PLAN)
    return first <= now.hour and now <= last_round_today(now)


def main(dry_run: bool = False) -> int:
    started = datetime.now(BRT)
    while True:
        now = datetime.now(BRT)
        if now - started > MAX_RUNTIME:
            print("Tempo máximo do job: encerrando (a próxima execução assume).")
            return 0
        if not in_hours(now):
            time.sleep(60)  # madrugada: só espera o primeiro horário
            continue
        sync_down()
        state = load_state()
        slot = due_slot(now, state.get("last_slot", ""))
        if slot:
            print(f"\n######## Rodada {slot} ########")
            state["last_slot"] = slot
            save_state(state)  # marca antes de postar: se cair no meio, não repete a rodada
            if not dry_run:
                sync_up(f"estado: rodada {slot} iniciada")
            try:
                run(dry_run)
            except Exception as e:  # uma rodada com erro não derruba o robô
                print(f"! erro na rodada: {e}", file=sys.stderr)
            if not dry_run:
                sync_up(f"estado: rodada {slot}")
        time.sleep(30)


if __name__ == "__main__":
    sys.exit(main("--dry-run" in sys.argv))
