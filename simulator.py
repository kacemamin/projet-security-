"""Simulation pédagogique d'un rançongiciel sur un registre fictif en mémoire."""


class IncidentSimulator:
    def __init__(self, registry, logger):
        self.registry = registry
        self.logger = logger

    def block_available_files(self):
        results = []
        for file in self.registry.files:
            result = self.registry.set_state(file["id"], "bloque")
            self.logger.add("BLOCK", file["id"], result)
            results.append({"id": file["id"], "result": result})
        return results

    def restore_blocked_files(self):
        """Restore each synthetic file to the state recorded when its scenario loaded."""
        restored = 0
        for file_id, initial_state in self.registry.initial_states.items():
            result = self.registry.set_state(file_id, initial_state)
            self.logger.add("RESTORE", file_id, result)
            if result == "SUCCESS":
                restored += 1
        return restored
