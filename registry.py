"""Registre entièrement fictif et conservé en mémoire pour le mini-projet P4."""
from __future__ import annotations


class FileRegistry:
    """Stores synthetic file metadata and states; never opens or changes real files."""

    VALID_STATES = {"disponible", "bloque"}

    def __init__(self, files):
        self.files: list[dict] = []
        self.initial_states: dict[str, str] = {}
        self._validate_and_load(files)

    def _validate_and_load(self, files):
        seen_ids = set()
        for item in files:
            if not isinstance(item, dict):
                raise ValueError("Chaque fichier fictif doit être un objet.")
            file_id = str(item.get("id", "")).strip().upper()
            name = str(item.get("name", "")).strip()
            state = str(item.get("state", "disponible")).strip().lower()
            if not file_id or not name:
                raise ValueError("Chaque fichier fictif doit avoir un ID et un nom.")
            if file_id in seen_ids:
                raise ValueError(f"Identifiant de fichier dupliqué : {file_id}")
            if state not in self.VALID_STATES:
                raise ValueError(f"État invalide pour {file_id} : {state}")
            seen_ids.add(file_id)
            record = {"id": file_id, "name": name, "state": state}
            self.files.append(record)
            self.initial_states[file_id] = state

    def get_file(self, file_id):
        wanted = str(file_id).strip().upper()
        return next((item for item in self.files if item["id"] == wanted), None)

    def add_file(self, file_id, name):
        file_id = str(file_id).strip().upper()
        name = str(name).strip()
        if not file_id or not name:
            raise ValueError("ID et nom obligatoires.")
        if self.get_file(file_id):
            raise ValueError("Identifiant déjà utilisé.")
        if any(item["name"].casefold() == name.casefold() for item in self.files):
            raise ValueError("Un fichier fictif avec ce nom existe déjà.")
        record = {"id": file_id, "name": name, "state": "disponible"}
        self.files.append(record)
        self.initial_states[file_id] = "disponible"
        return record

    def set_state(self, file_id, new_state):
        new_state = str(new_state).strip().lower()
        if new_state not in self.VALID_STATES:
            raise ValueError("État demandé invalide.")
        record = self.get_file(file_id)
        if record is None:
            return "NOT_FOUND"
        if record["state"] == new_state:
            return "ALREADY_" + new_state.upper()
        previous = record["state"]
        record["state"] = new_state
        return "SUCCESS"

    def set_initial_state(self, file_id, state):
        """Set a synthetic baseline state for a demonstration test."""
        state = str(state).strip().lower()
        if state not in self.VALID_STATES:
            raise ValueError("État initial invalide.")
        record = self.get_file(file_id)
        if record is None:
            return "NOT_FOUND"
        result = self.set_state(file_id, state)
        if result in {"SUCCESS", "ALREADY_BLOQUE", "ALREADY_DISPONIBLE"}:
            self.initial_states[record["id"]] = state
        return result

    def reset_all_available(self):
        results = []
        for record in self.files:
            result = self.set_state(record["id"], "disponible")
            self.initial_states[record["id"]] = "disponible"
            results.append((record["id"], result))
        return results

    def restore_initial_states(self):
        return [
            (record["id"], self.set_state(record["id"], self.initial_states[record["id"]]))
            for record in self.files
        ]

    def count_states(self):
        return {
            state: sum(1 for item in self.files if item["state"] == state)
            for state in self.VALID_STATES
        }

    def counter_summary(self):
        counts = self.count_states()
        return (
            f"Registre en mémoire : {len(self.files)} fichiers fictifs distincts\n"
            f"Disponibles : {counts['disponible']}\nBloqués : {counts['bloque']}"
        )
