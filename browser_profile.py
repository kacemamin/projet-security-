"""Helpers for fictitious browser-profile demonstrations (no real browser access)."""
from __future__ import annotations


def build_fictitious_profile(identifiants: int, cookies: int, historique: int,
                             historique_absent: bool = False) -> dict[str, list[str]]:
    """Build synthetic entries only; this function never reads a real browser profile."""
    values = {
        "identifiants": identifiants,
        "cookies": cookies,
        "historique": historique,
    }
    for category, count in values.items():
        if isinstance(count, bool) or not isinstance(count, int) or not 0 <= count <= 100:
            raise ValueError(f"Le nombre d'entrées pour {category} doit être compris entre 0 et 100.")

    profile = {
        "identifiants": [f"identifiant_fictif_{i + 1}" for i in range(identifiants)],
        "cookies": [f"cookie_fictif_{i + 1}" for i in range(cookies)],
    }
    if not historique_absent:
        profile["historique"] = [f"historique_fictif_{i + 1}" for i in range(historique)]
    return profile
