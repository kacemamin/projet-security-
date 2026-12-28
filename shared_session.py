"""Signal local entre la calculatrice (app 1) et la console (app 2).

Le fichier d'état est un simple indicateur pédagogique local. Il ne modifie pas
les permissions Windows et n'accorde aucun accès en dehors du dossier de démo.
"""
from datetime import datetime, timezone, timedelta
from pathlib import Path
import json
import os

BASE_DIR = Path(__file__).resolve().parent
RUNTIME_DIR = BASE_DIR / "runtime"
SESSION_FILE = RUNTIME_DIR / "calculator_session.json"
ACTIVE_MAX_AGE_SECONDS = 4.0


def _now():
    return datetime.now(timezone.utc)


def _read_raw():
    try:
        return json.loads(SESSION_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, TypeError):
        return {}


def _write(data):
    RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
    temporary = SESSION_FILE.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, indent=2), encoding="utf-8")
    os.replace(temporary, SESSION_FILE)


def reset_session():
    """Set an inactive initial state when the calculator app starts."""
    _write({
        "calculator_in_use": False,
        "calculation_count": 0,
        "last_result": "",
        "updated_at": _now().isoformat(),
    })


def mark_calculation(result):
    old = _read_raw()
    _write({
        "calculator_in_use": True,
        "calculation_count": int(old.get("calculation_count", 0)) + 1,
        "last_result": str(result),
        "updated_at": _now().isoformat(),
    })


def heartbeat(active=True):
    old = _read_raw()
    old["calculator_in_use"] = bool(active)
    old["updated_at"] = _now().isoformat()
    if not active:
        old["last_session_event"] = "calculator_closed"
    _write(old)


def read_status():
    """Return active only while the calculator app keeps sending heartbeats."""
    data = _read_raw()
    if not data.get("calculator_in_use"):
        return {**data, "active": False}
    try:
        updated = datetime.fromisoformat(data["updated_at"])
        age = (_now() - updated).total_seconds()
        active = 0 <= age <= ACTIVE_MAX_AGE_SECONDS
    except (KeyError, TypeError, ValueError):
        active = False
    return {**data, "active": active}
