"""Reposição opcional de um GLM ausente, sem escrever no cache dos aplicativos."""
from datetime import timedelta
from http.client import HTTPException
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Lock

from . import lightning
from .collect import encode

MAX_REQUESTS = lightning.SLOTS + 2  # até dois catálogos, inclusive as tentativas
MAX_BYTES = 40 * 1024**2
BUDGET = 35


def recover(cache, decision, start, read, clock):
    """Manter um cache válido. Na falha, tentar o mesmo leitor GLM da NOAA uma vez."""
    old, counts = read(cache, decision)
    if old["status"] == "received":
        return decision, dict(old, route="cache"), counts
    if start - decision < timedelta(minutes=4):
        return decision, dict(old, route="insufficient_time"), {}

    # O leitor usa até cinco tarefas concorrentes. Reservar o teto de cada arquivo
    # antes da consulta e só liberar a diferença após uma resposta completa.
    guard = Lock()
    used = dict(requests=0, bytes_reserved=0)
    reserve = lightning.MAX_FILE + 1  # o leitor lê um byte a mais para detectar excesso

    def limited(url):
        with guard:
            if (used["requests"] >= MAX_REQUESTS or
                    used["bytes_reserved"] + reserve > MAX_BYTES):
                raise ValueError("Limite de reposição GLM")
            used["requests"] += 1
            used["bytes_reserved"] += reserve
        response = lightning._get(url)
        with guard:
            used["bytes_reserved"] -= reserve - len(response)
        return response

    fallback = dict(old, route="failed")
    try:
        bulletin = lightning.capture(fetch=limited, clock=clock, budget=BUDGET)
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder/"lightning.json").write_bytes(encode(bulletin))
            check = clock()
            info, counts = read(folder, check)
        if info["status"] == "received":
            return check, dict(info, route="direct", cache_status=old["status"], **used), counts
        fallback["recovery_status"] = info["status"]
        fallback["recovery_received"] = bulletin.get("received", 0)
        fallback["recovery_errors"] = bulletin.get("errors", {})
    except (OSError, HTTPException, ValueError, TypeError, RuntimeError, KeyError,
            IndexError, AttributeError, ImportError, OverflowError):
        fallback["recovery_status"] = "unavailable"
    return clock(), dict(fallback, **used), {}
