from pathlib import Path
import json

def load_scenario(path):
    path = Path(path)
    if not path.is_absolute():
        path = Path(__file__).resolve().parent / path
    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)
    if "files" not in data or "browser_profile" not in data:
        raise ValueError("Le scénario doit contenir 'files' et 'browser_profile'.")
    return data
