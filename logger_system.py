"""Journal partagé entre les deux applications Silent Execution.

Chaque processus ajoute des événements horodatés dans un fichier JSONL commun.
Le journal de l'Application 2 relit le fichier pour afficher aussi les actions
réalisées dans l'Application 1.
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DEFAULT_JOURNAL_PATH = BASE_DIR / "logs" / "shared_journal.jsonl"


class EventLogger:
    def __init__(self, journal_path=None):
        # In-memory by default, which keeps unit tests isolated. Both GUI apps
        # explicitly pass DEFAULT_JOURNAL_PATH to share the persistent journal.
        self.journal_path = Path(journal_path) if journal_path else None
        self.events: list[str] = []
        self.current_user = "SYSTEM"
        self.refresh()

    def set_user(self, username):
        self.current_user = str(username or "ANONYMOUS")

    @staticmethod
    def _format_event(record):
        return (
            f"[{record.get('timestamp', 'DATE_INCONNUE')}] "
            f"USER={record.get('user', 'ANONYMOUS')} | "
            f"{record.get('action', 'ACTION_INCONNUE')} | "
            f"{record.get('identifier', '—')} | "
            f"{record.get('result', '')}"
        )

    def add(self, action, identifier, result, user=None):
        timestamp = datetime.now().astimezone().isoformat(timespec="seconds")
        record = {
            "timestamp": timestamp,
            "user": str(user or self.current_user),
            "action": str(action),
            "identifier": str(identifier),
            "result": str(result),
        }
        formatted = self._format_event(record)
        if self.journal_path is None:
            self.events.append(formatted)
            return formatted
        self.journal_path.parent.mkdir(parents=True, exist_ok=True)
        # Append-only JSONL: each application writes one short complete record.
        with self.journal_path.open("a", encoding="utf-8", newline="\n") as stream:
            stream.write(json.dumps(record, ensure_ascii=False) + "\n")
            stream.flush()
        self.refresh()
        return formatted

    def refresh(self):
        """Reload events written by both processes since the previous refresh."""
        if self.journal_path is None:
            return list(self.events)
        loaded = []
        try:
            with self.journal_path.open("r", encoding="utf-8") as stream:
                for raw_line in stream:
                    line = raw_line.strip()
                    if not line:
                        continue
                    try:
                        record = json.loads(line)
                        if isinstance(record, dict):
                            loaded.append(self._format_event(record))
                    except json.JSONDecodeError:
                        # Ignore a malformed or interrupted final line, not the journal.
                        continue
        except FileNotFoundError:
            pass
        self.events = loaded
        return list(self.events)

    def save(self, path="logs/operator_journal.txt"):
        """Export the shared journal to a human-readable text file."""
        self.refresh()
        target = Path(path)
        if not target.is_absolute():
            target = BASE_DIR / target
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("\n".join(self.events) + ("\n" if self.events else ""), encoding="utf-8")
        return target
