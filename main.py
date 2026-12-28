"""Lanceur des deux applications indépendantes Silent Execution."""
import subprocess
import sys
import tkinter as tk
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
BG = "#080f1d"
PANEL = "#101b2d"
TEXT = "#edf3ff"
CYAN = "#48d9d0"
MUTED = "#91a5c2"


def launch(script):
    path = BASE_DIR / script
    subprocess.Popen([sys.executable, str(path)], cwd=str(BASE_DIR))


root = tk.Tk()
root.title("Silent Execution — Lanceur des deux applications")
root.geometry("680x500")
root.resizable(False, False)
root.configure(bg=BG)

brand = tk.Frame(root, bg=BG)
brand.pack(pady=(34, 5))
mark = tk.Frame(brand, bg="#7667f5", width=50, height=50)
mark.pack(side="left", padx=(0, 14))
mark.pack_propagate(False)
tk.Label(mark, text="SE", bg="#7667f5", fg="white", font=("Segoe UI", 15, "bold")).pack(expand=True)
tk.Label(brand, text="SILENT EXECUTION", bg=BG, fg=TEXT,
         font=("Segoe UI", 24, "bold")).pack(side="left")
tk.Label(root, text="P4  •  DEUX APPLICATIONS PYTHON INDÉPENDANTES",
         bg=BG, fg=CYAN, font=("Segoe UI", 10, "bold")).pack(pady=(3, 0))
tk.Frame(root, bg="#263b59", height=1).pack(fill="x", padx=55, pady=(20, 0))

tk.Label(root, text="Lancez les deux fenêtres. Après le premier calcul réussi\n"
                   "dans l'application 1, l'application 2 active la simulation\n"
                   "des fichiers fictifs conservés dans un registre Python en mémoire.",
         bg=BG, fg=MUTED, font=("Segoe UI", 10), justify="center").pack(pady=22)

for title, subtitle, script, color in [
    ("APPLICATION 1 — UTILISATEUR 1", "Calculatrice indépendante • poste victime simulé", "calculator_app.py", "#1c765e"),
    ("APPLICATION 2 — UTILISATEUR 2", "Console opérateur • registre fictif en mémoire", "operator_app.py", "#87394b"),
]:
    button = tk.Button(root, text=title + "\n" + subtitle,
                       command=lambda s=script: launch(s),
                       bg=color, fg="white", activebackground=color,
                       activeforeground="white", relief="flat", bd=0,
                       font=("Segoe UI", 10, "bold"), cursor="hand2",
                       padx=18, pady=16)
    button.pack(fill="x", padx=62, pady=7)

tk.Label(root, text="Deux scénarios fictifs sont fournis dans le dossier scenarios/.",
         bg=BG, fg=MUTED, font=("Segoe UI", 8)).pack(side="bottom", pady=20)

root.mainloop()
