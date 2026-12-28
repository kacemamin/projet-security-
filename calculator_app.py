"""Application 1 : calculatrice simple de l'Utilisateur 1.

Les fichiers fictifs et leurs états sont simulés dans le registre Python de l'application 2.
Cette application ne contient aucune fonction d'importation ou de gestion de fichiers.
"""
import tkinter as tk

from calculator import CalculatorFrame
from shared_session import reset_session, mark_calculation, heartbeat
from logger_system import EventLogger, DEFAULT_JOURNAL_PATH

BG = "#080f1d"
PANEL = "#101b2d"
TEXT = "#edf3ff"
MUTED = "#91a5c2"
GREEN = "#4bd6a0"
CYAN = "#48d9d0"
BORDER = "#263b59"


class VictimCalculatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Calculatrice — Utilisateur 1 | Silent Execution")
        self.root.geometry("600x650")
        self.root.minsize(560, 600)
        self.root.configure(bg=BG)
        self.active = False
        self.closed = False
        self.logger = EventLogger(DEFAULT_JOURNAL_PATH)
        self.logger.set_user("utilisateur1")
        self.logger.add("CALCULATOR_APP_OPENED", "UTILISATEUR1", "SUCCESS")
        reset_session()
        self._build()
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.root.after(1000, self._heartbeat_loop)

    def _build(self):
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=30, pady=(28, 8))
        mark = tk.Frame(header, bg="#7667f5", width=48, height=48)
        mark.pack(side="left", padx=(0, 14))
        mark.pack_propagate(False)
        tk.Label(mark, text="U1", bg="#7667f5", fg="white", font=("Segoe UI", 15, "bold")).pack(expand=True)
        titlebox = tk.Frame(header, bg=BG)
        titlebox.pack(side="left", anchor="center")
        tk.Label(titlebox, text="CALCULATRICE", bg=BG, fg=TEXT,
                 font=("Segoe UI", 23, "bold")).pack(anchor="w")
        tk.Label(titlebox, text="APPLICATION 1  /  UTILISATEUR 1", bg=BG, fg=CYAN,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(2, 0))
        tk.Frame(self.root, bg=BORDER, height=1).pack(fill="x", padx=30, pady=(10, 12))

        card = tk.Frame(self.root, bg=PANEL, highlightbackground=BORDER, highlightthickness=1)
        card.pack(fill="x", padx=30, pady=(18, 16))
        tk.Label(card, text="ESPACE DE CALCUL", bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=20, pady=(16, 0))
        self.calculator = CalculatorFrame(
            card,
            on_calculation=self._on_calculation,
            on_error=self._on_calculation_error,
        )
        self.calculator.pack(fill="x", padx=20, pady=(12, 22))

        self.status_var = tk.StringVar(value="Prêt — effectuez un calcul.")
        status_card = tk.Frame(self.root, bg="#12352f", highlightbackground="#205a4c", highlightthickness=1)
        status_card.pack(fill="x", padx=30, pady=(4, 14))
        tk.Label(status_card, text="ÉTAT DE LA SESSION", bg="#12352f", fg="#8bd9bd",
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=14, pady=(9, 2))
        tk.Label(status_card, textvariable=self.status_var, bg="#12352f", fg=GREEN,
                 font=("Segoe UI", 9, "bold"), wraplength=500,
                 justify="left").pack(fill="x", padx=14, pady=(0, 10))

        tk.Label(
            self.root,
            text="Le calcul déclenche l'autorisation de la simulation dans l'application 2.\n"
                 "Tous les fichiers restent fictifs et en mémoire : aucun fichier réel n'est touché.",
            bg=BG, fg=MUTED, font=("Segoe UI", 9), justify="center",
            wraplength=520,
        ).pack(padx=25, pady=(12, 8))

        tk.Label(self.root, text="P4 • Calculatrice indépendante • Poste victime simulé",
                 bg=BG, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(side="bottom", pady=14)

    def _on_calculation(self, expression, result):
        self.active = True
        mark_calculation(result)
        self.logger.add("CALCULATION", "CALCULATRICE",
                        f"EXPRESSION={expression} RESULT={result}")
        self.status_var.set(
            f"Calcul effectué : {expression} = {result} — activité signalée à l'application 2."
        )

    def _on_calculation_error(self, expression, reason):
        self.logger.add("CALCULATION_ERROR", "CALCULATRICE",
                        f"EXPRESSION={expression} RESULT={reason}")
        self.status_var.set("Calcul invalide — aucune activité de simulation supplémentaire signalée.")

    def _heartbeat_loop(self):
        if self.closed:
            return
        if self.active:
            heartbeat(True)
        self.root.after(1000, self._heartbeat_loop)

    def close(self):
        self.closed = True
        heartbeat(False)
        self.logger.add("CALCULATOR_APP_CLOSED", "UTILISATEUR1", "SUCCESS")
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = VictimCalculatorApp(root)
    root.mainloop()
