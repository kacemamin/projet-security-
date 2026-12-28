"""Application 2 : console opérateur pour un incident entièrement fictif en mémoire."""
import json
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path

from browser_profile import build_fictitious_profile
from registry import FileRegistry
from simulator import IncidentSimulator
from logger_system import EventLogger, DEFAULT_JOURNAL_PATH
from shared_session import read_status
from scenarios import load_scenario

BASE_DIR = Path(__file__).resolve().parent
SCENARIO_FILES = {
    "Scénario 1 — Profil complet": "scenario_1.json",
    "Scénario 2 — Historique absent": "scenario_2.json",
}
LOG_PATH = BASE_DIR / "logs" / "operator_journal.txt"

BG = "#080f1d"
PANEL = "#101b2d"
PANEL_ALT = "#16253b"
BORDER = "#263b59"
TEXT = "#edf3ff"
MUTED = "#91a5c2"
ACCENT = "#7667f5"
CYAN = "#48d9d0"
GREEN = "#4bd6a0"
ORANGE = "#ffbd69"
RED = "#ff6f86"


class OperatorConsoleApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Console opérateur — Utilisateur 2 | Silent Execution")
        self.root.geometry("1460x900")
        self.root.minsize(1180, 760)
        self.root.configure(bg=BG)
        self.logger = EventLogger(DEFAULT_JOURNAL_PATH)
        self.logger.set_user("utilisateur2")
        self.logger.add("OPERATOR_APP_OPENED", "UTILISATEUR2", "SUCCESS")
        self.registry = None
        self.simulator = None
        self.profile = {}
        self.profile_configured = False
        self.profile_read_done = False
        self.current_scenario = "Scénario 1 — Profil complet"
        self.scenario_var = None
        self.permission_active = False
        self.last_calculation_count = 0
        self.journal_window = None
        self.journal_tree = None
        self.journal_detail = None
        self.journal_summary_var = None
        self._style()
        self._build()
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self._load_scenario_file("scenario_1.json", record_event=True)
        self._poll_calculator()

    def _style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background=BG)
        style.configure("TLabel", background=BG, foreground=TEXT, font=("Segoe UI", 10))
        style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=(13, 9),
                        background="#1b2c46", foreground=TEXT, borderwidth=0, relief="flat")
        style.map("TButton", background=[("active", "#2a4164"), ("disabled", "#172337")],
                  foreground=[("disabled", "#60718a")])
        style.configure("Accent.TButton", background=ACCENT, foreground="white",
                        font=("Segoe UI", 10, "bold"), padding=(14, 10))
        style.map("Accent.TButton", background=[("active", "#9185ff")])
        style.configure("Danger.TButton", background="#a33d58", foreground="white",
                        font=("Segoe UI", 10, "bold"), padding=(14, 10))
        style.map("Danger.TButton", background=[("active", "#c14d69")])
        style.configure("Success.TButton", background="#167b68", foreground="white",
                        font=("Segoe UI", 10, "bold"), padding=(14, 10))
        style.map("Success.TButton", background=[("active", "#20977f")])
        style.configure("Treeview", background=PANEL_ALT, fieldbackground=PANEL_ALT,
                        foreground=TEXT, rowheight=36, borderwidth=0, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", background="#223653", foreground="#dce8fb",
                        font=("Segoe UI", 9, "bold"), relief="flat", padding=(9, 11))
        style.map("Treeview.Heading", background=[("active", "#2d4668")])
        style.map("Treeview", background=[("selected", ACCENT)], foreground=[("selected", "white")])
        style.configure("Vertical.TScrollbar", background=PANEL_ALT, troughcolor=BG, bordercolor=BG, arrowsize=14)
        style.configure("Horizontal.TScrollbar", background=PANEL_ALT, troughcolor=BG, bordercolor=BG, arrowsize=14)

    def _panel(self, parent, title, subtitle=""):
        panel = tk.Frame(parent, bg=PANEL, highlightbackground=BORDER, highlightthickness=1, bd=0)
        tk.Label(panel, text=title, bg=PANEL, fg=TEXT,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=16, pady=(14, 4))
        if subtitle:
            tk.Label(panel, text=subtitle, bg=PANEL, fg=MUTED,
                     font=("Segoe UI", 8)).pack(anchor="w", padx=16, pady=(0, 10))
        return panel

    def _build(self):
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=28, pady=(22, 16))
        brand = tk.Frame(header, bg=BG)
        brand.pack(side="left")
        mark = tk.Frame(brand, bg=ACCENT, width=48, height=48)
        mark.pack(side="left", padx=(0, 13))
        mark.pack_propagate(False)
        tk.Label(mark, text="SE", bg=ACCENT, fg="white", font=("Segoe UI", 15, "bold")).pack(expand=True)
        titlebox = tk.Frame(brand, bg=BG)
        titlebox.pack(side="left")
        tk.Label(titlebox, text="SILENT EXECUTION", bg=BG, fg=TEXT,
                 font=("Segoe UI", 23, "bold")).pack(anchor="w")
        tk.Label(titlebox, text="P4  •  CONSOLE OPÉRATEUR  /  UTILISATEUR 2",
                 bg=BG, fg=CYAN, font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(2, 0))
        self.permission_badge = tk.Label(header, text="●  EN ATTENTE DU CALCUL",
                                         bg="#302b22", fg=ORANGE,
                                         font=("Segoe UI", 9, "bold"), padx=16, pady=10)
        self.permission_badge.pack(side="right", anchor="center")
        tk.Frame(self.root, bg="#263b59", height=1).pack(fill="x", padx=28, pady=(0, 14))

        status_panel = self._panel(
            self.root, "Détection de l'activité de l'Utilisateur 1",
            "Un calcul réussi dans l'application 1 active les actions de simulation fictive dans cette console."
        )
        status_panel.pack(fill="x", padx=28, pady=(0, 14))
        self.status_var = tk.StringVar(value="En attente du calcul de l'Utilisateur 1. Les fichiers affichés sont des données fictives.")
        tk.Label(status_panel, textvariable=self.status_var, bg=PANEL, fg=TEXT,
                 font=("Segoe UI", 10), anchor="w", justify="left", wraplength=1250).pack(
                     fill="x", padx=14, pady=(0, 12))

        toolbar = tk.Frame(self.root, bg=BG)
        toolbar.pack(fill="x", padx=28, pady=(0, 14))
        scenario_row = tk.Frame(toolbar, bg=BG)
        scenario_row.pack(fill="x", pady=(0, 7))
        tk.Label(scenario_row, text="SCÉNARIO FICTIF", bg=BG, fg=MUTED,
                 font=("Segoe UI", 9, "bold")).pack(side="left", padx=(0, 10))
        self.scenario_var = tk.StringVar(value="Scénario 1 — Profil complet")
        self.scenario_combo = ttk.Combobox(
            scenario_row, textvariable=self.scenario_var,
            values=list(SCENARIO_FILES.keys()), state="readonly", width=34
        )
        self.scenario_combo.pack(side="left", padx=(0, 8))
        self.load_scenario_button = ttk.Button(
            scenario_row, text="Charger scénario", command=self.load_selected_scenario
        )
        self.load_scenario_button.pack(side="left")

        profile_row = tk.Frame(toolbar, bg=BG)
        profile_row.pack(fill="x", pady=(0, 7))
        tk.Label(profile_row, text="PROFIL NAVIGATEUR FICTIF", bg=BG, fg=MUTED,
                 font=("Segoe UI", 9, "bold")).pack(side="left")
        self.configure_profile_button = ttk.Button(
            profile_row, text="Configurer profil", command=self.configure_profile_dialog
        )
        self.configure_profile_button.pack(side="left", padx=(10, 6))
        self.read_profile_button = ttk.Button(
            profile_row, text="Simuler lecture du profil", command=self.simulate_profile_read
        )
        self.read_profile_button.pack(side="left", padx=6)

        action_row = tk.Frame(toolbar, bg=BG)
        action_row.pack(fill="x")
        self.run_simulation_button = ttk.Button(
            action_row, text="Lancer la simulation", style="Accent.TButton",
            command=self.run_simulation
        )
        self.run_simulation_button.pack(side="left", padx=(0, 7))
        self.select_block_button = ttk.Button(
            action_row, text="Bloquer sélection", style="Danger.TButton",
            command=self.block_selected_files
        )
        self.select_block_button.pack(side="left", padx=7)
        self.select_restore_button = ttk.Button(
            action_row, text="Restaurer sélection", style="Success.TButton",
            command=self.restore_selected_files
        )
        self.select_restore_button.pack(side="left", padx=7)
        self.select_all_button = ttk.Button(
            action_row, text="Tout sélectionner", command=self.toggle_select_all_files
        )
        self.select_all_button.pack(side="left", padx=7)

        # Advanced test/setup actions are grouped in one menu to keep the main
        # operator toolbar compact without removing any P4 test capability.
        self.tools_menu_button = ttk.Menubutton(action_row, text="Outils de test ▾")
        self.tools_menu = tk.Menu(self.tools_menu_button, tearoff=0)
        self.tools_menu.add_command(label="Préparer un fichier sélectionné déjà BLOQUÉ (F02)",
                                     command=self.mark_initial_blocked)
        self.tools_menu.add_command(label="Réinitialiser toutes les entrées DISPONIBLES",
                                     command=self.reset_all_available)
        self.tools_menu.add_command(label="Double BLOCK sur le fichier F01 sélectionné",
                                     command=self.double_block_selected)
        self.tools_menu.add_command(label="Restaurer toutes les entrées à leur état initial",
                                     command=self.restore_files)
        self.tools_menu_button["menu"] = self.tools_menu
        self.tools_menu_button.pack(side="left", padx=7)

        body = tk.Frame(self.root, bg=BG)
        body.pack(fill="both", expand=True, padx=28, pady=(0, 18))
        body.grid_columnconfigure(0, weight=8)
        body.grid_columnconfigure(1, weight=4)
        body.grid_rowconfigure(0, weight=1)

        left = tk.Frame(body, bg=BG)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        right = tk.Frame(body, bg=BG)
        right.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        profile = self._panel(left, "Profil navigateur fictif", "Catégories et nombres d'entrées traitées")
        profile.pack(fill="x", pady=(0, 10))
        self.profile_text = tk.Text(profile, height=4, bg="#0b1728", fg=CYAN,
                                    relief="flat", font=("Cascadia Code", 10), padx=13, pady=10,
                                    insertbackground=TEXT, highlightthickness=1, highlightbackground=BORDER)
        self.profile_text.pack(fill="x", padx=12, pady=(0, 12))
        self.profile_text.insert("end", "Aucun profil fictif lu. Configurez les nombres d'entrées, puis lancez la lecture simulée. Aucun vrai navigateur n'est consulté.")
        self.profile_text.configure(state="disabled")

        files = self._panel(left, "Registre des fichiers fictifs (mémoire)",
                            "Les états sont simulés en Python. Aucun fichier réel n'est ouvert, verrouillé, chiffré ou modifié.")
        files.pack(fill="both", expand=True)
        table_wrap = tk.Frame(files, bg=PANEL)
        table_wrap.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        columns = ("id", "name", "state")
        self.tree = ttk.Treeview(table_wrap, columns=columns, show="headings", height=13, selectmode="extended")
        for col, title in (("id", "ID FICTIF"), ("name", "NOM DU FICHIER"), ("state", "ÉTAT SIMULÉ")):
            self.tree.heading(col, text=title)
        self.tree.column("id", width=110, anchor="center", stretch=False)
        self.tree.column("name", width=360, anchor="w", stretch=True)
        self.tree.column("state", width=190, anchor="center", stretch=False)
        yscroll = ttk.Scrollbar(table_wrap, orient="vertical", command=self.tree.yview)
        xscroll = ttk.Scrollbar(table_wrap, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        self.tree.bind("<<TreeviewSelect>>", self._update_select_all_button_label)
        yscroll.grid(row=0, column=1, sticky="ns")
        xscroll.grid(row=1, column=0, sticky="ew")
        table_wrap.grid_rowconfigure(0, weight=1)
        table_wrap.grid_columnconfigure(0, weight=1)
        self.tree.tag_configure("available", foreground=GREEN, background="#16283a")
        self.tree.tag_configure("blocked", foreground=ORANGE, background="#302536")

        metrics = self._panel(right, "Compteurs et résultat", "Fichiers distincts, tentatives et changements réels")
        metrics.pack(fill="x", pady=(0, 10))
        self.counter_var = tk.StringVar(value="En attente d'autorisation de démonstration.")
        tk.Label(metrics, textvariable=self.counter_var, bg=PANEL, fg=TEXT,
                 justify="left", anchor="w", font=("Cascadia Code", 10), padx=15, pady=15).pack(fill="x")

        journal = self._panel(
            right, "Journal d'audit", "Toutes les activités des deux utilisateurs, dans une fenêtre dédiée."
        )
        journal.pack(fill="both", expand=True)
        journal_body = tk.Frame(journal, bg=PANEL)
        journal_body.pack(fill="both", expand=True, padx=14, pady=(4, 14))
        self.journal_summary_var = tk.StringVar(value="Aucun événement chargé.")
        tk.Label(journal_body, textvariable=self.journal_summary_var, bg=PANEL,
                 fg=MUTED, font=("Segoe UI", 9), justify="left", wraplength=360).pack(
                     anchor="w", pady=(0, 14)
                 )
        ttk.Button(
            journal_body, text="▤  Voir le journal complet", style="Accent.TButton",
            command=self.open_journal_window
        ).pack(fill="x", ipady=9)
        tk.Label(
            journal_body,
            text="Ouvre l'historique complet avec date, utilisateur, action, fichier et résultat.",
            bg=PANEL, fg=MUTED, font=("Segoe UI", 8), justify="left", wraplength=360
        ).pack(anchor="w", pady=(12, 0))

        tk.Label(self.root,
                 text="P4  •  CIBLES FICTIVES EN MÉMOIRE  •  AUCUN FICHIER UTILISATEUR N'EST MODIFIÉ",
                 bg=BG, fg="#7187a5", font=("Segoe UI", 8, "bold")).pack(side="bottom", pady=(0, 9))
        self._update_controls()

    def _poll_calculator(self):
        status = read_status()
        active = bool(status.get("active"))
        if active and not self.permission_active:
            self.permission_active = True
            self.logger.add("CALCULATOR_ACTIVITY_DETECTED", "UTILISATEUR1",
                            f"PERMISSION_DEMO_GRANTED COUNT={status.get('calculation_count', 0)}")
            if self.registry is None:
                self._initialize_shared_workspace()
        elif not active and self.permission_active:
            self.permission_active = False
            self.logger.add("CALCULATOR_ACTIVITY_ENDED", "UTILISATEUR1", "BLOCK_ACTIONS_DISABLED")
        self.last_calculation_count = int(status.get("calculation_count", self.last_calculation_count) or 0)
        if active:
            self.status_var.set(
                "Calculatrice de l'Utilisateur 1 ACTIVE — simulation fictive autorisée. "
                f"Dernier résultat : {status.get('last_result', '—')} | "
                f"Calculs effectués : {self.last_calculation_count}."
            )
            self.permission_badge.configure(text="●  AUTORISATION ACTIVE", bg="#15372f", fg=GREEN)
        else:
            self.status_var.set(
                "En attente du premier calcul de l'Utilisateur 1. Les actions de simulation restent désactivées jusqu'à son calcul."
            )
            self.permission_badge.configure(text="●  EN ATTENTE DU CALCUL", bg="#302b22", fg=ORANGE)
        self._update_controls()
        # Refresh journal independently of the file table, including User 1 calculations.
        self._refresh_journal()
        self.root.after(700, self._poll_calculator)

    def _update_controls(self):
        active = self.permission_active
        state = "normal" if active else "disabled"
        has_files = self.registry is not None and bool(self.registry.files)
        self.select_block_button.configure(state=state if has_files else "disabled")
        self.run_simulation_button.configure(state=state if has_files else "disabled")
        self.load_scenario_button.configure(state="normal")
        self.read_profile_button.configure(state=state)
        # Restore remains available after the calculator closes. Advanced test
        # commands are inside the Outils de test menu to reduce visible buttons.
        self.select_restore_button.configure(state="normal" if has_files else "disabled")
        self._update_select_all_button_label()

    def _initialize_shared_workspace(self):
        """Ensure that the default synthetic scenario is available in memory."""
        if self.registry is None:
            self._load_scenario_file("scenario_1.json")

    def load_selected_scenario(self):
        label = self.scenario_var.get().strip()
        filename = SCENARIO_FILES.get(label)
        if not filename:
            messagebox.showwarning("Scénario invalide", "Choisissez un scénario proposé.", parent=self.root)
            return
        self._load_scenario_file(filename)

    def _load_scenario_file(self, filename, record_event=True):
        """Load one JSON fixture into the in-memory registry; no disk data files are opened."""
        try:
            data = load_scenario(BASE_DIR / "scenarios" / filename)
            registry = FileRegistry(data["files"])
            profile = data["browser_profile"]
            valid_categories = {"identifiants", "cookies", "historique"}
            if not isinstance(profile, dict) or not set(profile).issubset(valid_categories):
                raise ValueError("Le profil doit contenir uniquement les catégories fictives autorisées.")
            if any(not isinstance(items, list) for items in profile.values()):
                raise ValueError("Chaque catégorie du profil fictif doit être une liste.")
        except (OSError, ValueError, KeyError, TypeError) as exc:
            self.logger.add("SCENARIO_LOAD_ERROR", filename, str(exc))
            messagebox.showerror("Erreur de scénario", str(exc), parent=self.root)
            return False

        self.registry = registry
        self.simulator = IncidentSimulator(self.registry, self.logger)
        self.profile = profile
        self.profile_configured = True
        self.profile_read_done = False
        self.current_scenario = data.get("scenario_name", filename)
        for label, candidate in SCENARIO_FILES.items():
            if candidate == filename:
                self.scenario_var.set(label)
                break
        counts = self.registry.count_states()
        if record_event:
            self.logger.add(
                "SCENARIO_LOADED", self.current_scenario,
                f"FILES={len(self.registry.files)} AVAILABLE={counts['disponible']} BLOCKED={counts['bloque']} MODE=IN_MEMORY"
            )
        for item in self.registry.files:
            self.logger.add("FILE_INITIALIZED", item["id"], f"NAME={item['name']} STATE={item['state'].upper()}")
        self.counter_var.set(
            f"SCÉNARIO CHARGÉ : {self.current_scenario}\n"
            f"Fichiers fictifs : {len(self.registry.files)}\n"
            f"Disponibles : {counts['disponible']}\nBloqués : {counts['bloque']}\n"
            "Mode : registre en mémoire uniquement"
        )
        self._refresh_views()
        self._update_controls()
        self._save_log_silently()
        return True

    def configure_profile_dialog(self):
        """Configure only fictitious counters; no real browser data is accessed."""
        dialog = tk.Toplevel(self.root)
        dialog.title("Configurer le profil navigateur fictif")
        dialog.geometry("430x350")
        dialog.resizable(False, False)
        dialog.configure(bg=PANEL)
        tk.Label(dialog, text="PROFIL NAVIGATEUR FICTIF", bg=PANEL, fg=TEXT,
                 font=("Segoe UI", 13, "bold")).pack(anchor="w", padx=20, pady=(18, 5))
        tk.Label(dialog, text="Saisissez des nombres d'entrées inventées. Aucun navigateur réel n'est lu.",
                 bg=PANEL, fg=MUTED, wraplength=385, justify="left").pack(anchor="w", padx=20, pady=(0, 14))

        defaults = {"identifiants": 3, "cookies": 4, "historique": 5}
        current = {key: len(self.profile.get(key, [])) for key in defaults}
        vars_ = {
            key: tk.StringVar(value=str(len(self.profile[key]) if key in self.profile else defaults[key]))
            for key in defaults
        }
        rows = tk.Frame(dialog, bg=PANEL)
        rows.pack(fill="x", padx=20)
        for key, label in (("identifiants", "Identifiants"), ("cookies", "Cookies"), ("historique", "Historique")):
            line = tk.Frame(rows, bg=PANEL)
            line.pack(fill="x", pady=5)
            tk.Label(line, text=label, bg=PANEL, fg=TEXT, width=18, anchor="w").pack(side="left")
            ttk.Entry(line, textvariable=vars_[key], width=8).pack(side="left")
            tk.Label(line, text="entrée(s)", bg=PANEL, fg=MUTED).pack(side="left", padx=8)

        absent_var = tk.BooleanVar(value=(self.profile_configured and "historique" not in self.profile))
        tk.Checkbutton(dialog, text="La catégorie HISTORIQUE est absente", variable=absent_var,
                       bg=PANEL, fg=ORANGE, activebackground=PANEL, activeforeground=ORANGE,
                       selectcolor=PANEL_ALT).pack(anchor="w", padx=20, pady=(14, 6))

        def save_profile():
            try:
                numbers = {key: int(value.get().strip()) for key, value in vars_.items()}
                profile = build_fictitious_profile(
                    numbers["identifiants"], numbers["cookies"], numbers["historique"],
                    historique_absent=absent_var.get(),
                )
            except (ValueError, TypeError) as exc:
                messagebox.showerror("Valeurs invalides", str(exc), parent=dialog)
                return
            self.profile = profile
            self.profile_configured = True
            self.profile_read_done = False
            self.logger.add(
                "PROFILE_CONFIGURED", "PROFIL_FICTIF",
                f"IDENTIFIANTS={numbers['identifiants']} COOKIES={numbers['cookies']} "
                f"HISTORIQUE={'ABSENT' if absent_var.get() else numbers['historique']}"
            )
            self._refresh_views()
            self._save_log_silently()
            dialog.destroy()
            messagebox.showinfo("Profil configuré", "Profil fictif enregistré. Cliquez sur 'Simuler lecture du profil'.", parent=self.root)

        ttk.Button(dialog, text="Enregistrer", style="Accent.TButton", command=save_profile).pack(
            anchor="e", padx=20, pady=18
        )

    def simulate_profile_read(self):
        if not self._require_permission():
            return
        if not self.profile_configured:
            messagebox.showwarning("Profil manquant", "Cliquez d'abord sur 'Configurer profil'.", parent=self.root)
            return
        processed = 0
        summary = []
        self.profile_read_done = True
        for category in ("identifiants", "cookies", "historique"):
            if category not in self.profile:
                self.logger.add("PROFILE_CATEGORY_ABSENT", category.upper(), "ABSENTE ENTRIES=0")
                summary.append(f"{category.upper()}: ABSENTE — 0 entrée")
                continue
            count = len(self.profile[category])
            processed += count
            self.logger.add("PROFILE_CATEGORY_PROCESSED", category.upper(), f"ENTRIES={count}")
            summary.append(f"{category.upper()}: {count} entrée(s)")
        self.logger.add("PROFILE_READ_COMPLETE", "PROFIL_FICTIF", f"TOTAL_ENTRIES={processed}")
        self.counter_var.set(
            "LECTURE DU PROFIL FICTIF\n" + "\n".join(summary) + f"\nTOTAL TRAITÉ: {processed}"
        )
        self._refresh_views()
        self._save_log_silently()

    def _require_permission(self):
        # Re-read shared state at the point of action; UI-disabled buttons are not the only check.
        status = read_status()
        self.permission_active = bool(status.get("active"))
        if not self.permission_active:
            self._update_controls()
            self.logger.add("ACCESS_DENIED", "DEMO_FILES", "CALCULATOR_ACTIVITY_REQUIRED")
            messagebox.showwarning("Permission inactive", "L'Utilisateur 1 doit effectuer un calcul dans l'application 1.")
            self._refresh_views()
            return False
        return True

    def _selected_file_ids(self):
        selected = self.tree.selection()
        return [str(item) for item in selected if self.registry and self.registry.get_file(str(item))]

    def toggle_select_all_files(self):
        """Select every synthetic registry item, or clear the selection if all are selected."""
        item_ids = tuple(self.tree.get_children())
        if not item_ids:
            self._update_select_all_button_label()
            return

        selected = set(self.tree.selection())
        all_selected = all(item_id in selected for item_id in item_ids)
        if all_selected:
            self.tree.selection_remove(*item_ids)
            action = "DESELECT_ALL"
        else:
            self.tree.selection_set(*item_ids)
            action = "SELECT_ALL"

        selected_count = len(self.tree.selection())
        self.logger.add(
            "FILE_SELECTION_CHANGED", "REGISTRE_MEMOIRE",
            f"{action} SELECTED={selected_count} TOTAL={len(item_ids)}",
        )
        self._update_select_all_button_label()
        self._save_log_silently()

    def _update_select_all_button_label(self, _event=None):
        """Keep the button label synchronized with the current Treeview selection."""
        if not hasattr(self, "select_all_button") or not hasattr(self, "tree"):
            return
        item_ids = tuple(self.tree.get_children())
        selected = set(self.tree.selection())
        all_selected = bool(item_ids) and all(item_id in selected for item_id in item_ids)
        self.select_all_button.configure(
            text="Tout désélectionner" if all_selected else "Tout sélectionner",
            state="normal" if item_ids else "disabled",
        )

    def block_selected_files(self):
        if not self._require_permission() or self.registry is None:
            return
        selected_ids = self._selected_file_ids()
        if not selected_ids:
            messagebox.showwarning("Sélection requise", "Sélectionnez un ou plusieurs fichiers dans le tableau.", parent=self.root)
            return
        names = [self.registry.get_file(file_id)["name"] for file_id in selected_ids]
        confirmed = messagebox.askyesno(
            "Confirmer la simulation ciblée",
            "Cette action change uniquement l'état fictif des éléments dans le registre en mémoire.\n"
            "Aucun fichier utilisateur ne sera pris comme cible, verrouillé ou modifié.\n\n"
            + "\n".join(names) + "\n\nContinuer ?",
            parent=self.root,
        )
        if not confirmed:
            self.logger.add("SELECTED_BLOCK_CANCELLED", ",".join(selected_ids), "USER_CANCELLED")
            return
        results = []
        for file_id in selected_ids:
            try:
                result = self.registry.set_state(file_id, "bloque")
            except (OSError, ValueError) as exc:
                result = f"ERROR: {exc}"
            self.logger.add("BLOCK_SELECTED", file_id, result)
            results.append((file_id, result))
        changed = sum(1 for _, result in results if result == "SUCCESS")
        counts = self.registry.count_states()
        self.counter_var.set(
            f"BLOCAGE DE LA SÉLECTION\nTentatives: {len(results)}\nChangements d'état: {changed}\n"
            f"Disponibles: {counts['disponible']}\nFichiers bloqués distincts: {counts['bloque']}"
        )
        self._refresh_views()
        self._save_log_silently()
        failures = [(file_id, result) for file_id, result in results if str(result).startswith("ERROR:")]
        if failures:
            details = "\n".join(f"{file_id}: {result}" for file_id, result in failures)
            messagebox.showwarning(
                "Blocage incomplet",
                "Une erreur de simulation est survenue. Aucun fichier utilisateur n'a été modifié.\n\n"
                + details,
                parent=self.root,
            )
        else:
            messagebox.showinfo(
                "Blocage appliqué",
                f"{changed} changement(s) d'état simulé(s). Le registre reste en mémoire uniquement.",
                parent=self.root,
            )

    def restore_selected_files(self):
        if self.registry is None:
            return
        selected_ids = self._selected_file_ids()
        if not selected_ids:
            messagebox.showwarning("Sélection requise", "Sélectionnez un ou plusieurs fichiers dans le tableau.", parent=self.root)
            return
        restored = 0
        for file_id in selected_ids:
            initial_state = self.registry.initial_states.get(file_id, "disponible")
            try:
                result = self.registry.set_state(file_id, initial_state)
            except (OSError, ValueError) as exc:
                result = f"ERROR: {exc}"
            self.logger.add("RESTORE_SELECTED", file_id, f"TARGET={initial_state} RESULT={result}")
            if result == "SUCCESS":
                restored += 1
        counts = self.registry.count_states()
        self.counter_var.set(
            f"RESTAURATION DE LA SÉLECTION\nFichiers revenus à leur état initial: {restored}\n"
            f"Disponibles: {counts['disponible']}\nBloqués: {counts['bloque']}"
        )
        self._refresh_views()
        self._save_log_silently()

    def run_simulation(self):
        if not self._require_permission() or self.registry is None or self.simulator is None:
            return
        confirmed = messagebox.askyesno(
            "Lancer l'incident simulé",
            "La simulation va faire passer les fichiers fictifs de DISPONIBLE à BLOQUÉ dans le registre Python.\n\n"
            "Aucun fichier utilisateur ne sera pris comme cible, verrouillé, chiffré, renommé ou modifié.\n"
            "Vous pourrez ensuite restaurer les états initiaux. Continuer ?",
            parent=self.root,
        )
        if not confirmed:
            self.logger.add("BLOCK_CANCELLED", self.current_scenario or "SCENARIO", "USER_CANCELLED")
            self._refresh_views()
            return
        before = self.registry.count_states()
        results = self.simulator.block_available_files()
        after = self.registry.count_states()
        changed = sum(1 for item in results if item["result"] == "SUCCESS")
        self.logger.add("INCIDENT_SUMMARY", self.current_scenario or "SCENARIO",
                        f"ATTEMPTS={len(results)} STATE_CHANGES={changed} DISTINCT_BLOCKED={after['bloque']}")
        self.counter_var.set(
            f"AVANT INCIDENT\nDisponible: {before['disponible']} | Bloqué: {before['bloque']}\n"
            f"APRÈS INCIDENT\nDisponible: {after['disponible']} | Bloqué: {after['bloque']}\n\n"
            f"Tentatives: {len(results)}\nChangements d'état réels: {changed}\n"
            f"Fichiers bloqués distincts: {after['bloque']}"
        )
        self._refresh_views()
        self._save_log_silently()
        failures = [item for item in results if str(item["result"]).startswith("ERROR:")]
        if failures:
            details = "\n".join(f"{item['id']}: {item['result']}" for item in failures)
            messagebox.showwarning(
                "Simulation partielle",
                "Une erreur est survenue dans le registre fictif. Aucun fichier réel n'a été touché.\n\n" + details,
                parent=self.root,
            )

    def restore_files(self):
        if self.registry is None or self.simulator is None:
            return
        restored = self.simulator.restore_blocked_files()
        counts = self.registry.count_states()
        self.logger.add("RESTORE_SUMMARY", self.current_scenario or "SCENARIO",
                        f"RESTORED={restored} AVAILABLE={counts['disponible']} BLOCKED={counts['bloque']}")
        self.counter_var.set(
            f"RESTAURATION TERMINÉE\nEntrées revenues à l'état initial: {restored}\n"
            f"Disponibles: {counts['disponible']}\nBloqués: {counts['bloque']}"
        )
        self._refresh_views()
        self._save_log_silently()

    def mark_initial_blocked(self):
        """Prepare a file that must already be blocked at the beginning of a test."""
        if not self._require_permission() or self.registry is None:
            return
        selected_ids = self._selected_file_ids()
        if len(selected_ids) != 1:
            messagebox.showwarning("Sélection requise", "Sélectionnez exactement un fichier, par exemple F02.", parent=self.root)
            return
        file_id = selected_ids[0]
        if not messagebox.askyesno(
            "Préparer l'état initial",
            f"Marquer {file_id} comme déjà BLOQUÉ dans le registre fictif avant le test ?",
            parent=self.root,
        ):
            self.logger.add("INITIAL_BLOCK_CANCELLED", file_id, "USER_CANCELLED")
            return
        try:
            result = self.registry.set_initial_state(file_id, "bloque")
        except (OSError, ValueError) as exc:
            result = f"ERROR: {exc}"
        self.logger.add("INITIAL_STATE_SET", file_id, f"STATE=BLOQUE RESULT={result}")
        self.counter_var.set(
            f"ÉTAT INITIAL CONFIGURÉ\nFichier: {file_id}\nRésultat: {result}\n"
            "L'état initial fictif est maintenant BLOQUÉ pour ce scénario de test."
        )
        self._refresh_views()
        self._save_log_silently()

    def reset_all_available(self):
        if self.registry is None:
            return
        if not messagebox.askyesno(
            "Réinitialiser les fichiers de démonstration",
            "Cette action remet toutes les entrées fictives à DISPONIBLE et définit ce nouvel état comme référence. Continuer ?",
            parent=self.root,
        ):
            self.logger.add("RESET_ALL_CANCELLED", "REGISTRE_MEMOIRE", "USER_CANCELLED")
            return
        results = self.registry.reset_all_available()
        for file_id, result in results:
            self.logger.add("RESET_TO_AVAILABLE", file_id, result)
        counts = self.registry.count_states()
        self.counter_var.set(
            f"ESPACE RÉINITIALISÉ\nFichiers disponibles: {counts['disponible']}\n"
            f"Fichiers bloqués: {counts['bloque']}"
        )
        self._refresh_views()
        self._save_log_silently()

    def double_block_selected(self):
        """Run the complementary test in an isolated one-file in-memory register."""
        if not self._require_permission() or self.registry is None:
            return
        selected_ids = self._selected_file_ids()
        if len(selected_ids) != 1:
            messagebox.showwarning(
                "Sélection requise",
                "Sélectionnez uniquement l'identifiant F01 pour lancer le test complémentaire.",
                parent=self.root,
            )
            return
        if selected_ids[0] != "F01":
            messagebox.showwarning(
                "F01 requis",
                "Le test complémentaire officiel utilise le fichier fictif archive_opale_613.txt (ID F01).",
                parent=self.root,
            )
            return
        confirmed = messagebox.askyesno(
            "Double BLOCK — F01",
            "Le test utilise un registre temporaire en mémoire contenant un seul fichier fictif : "
            "F01 / archive_opale_613.txt. Deux BLOCK seront tentés, puis RESTORE sera exécuté. "
            "Le scénario actuellement chargé ne sera pas modifié. Continuer ?",
            parent=self.root,
        )
        if not confirmed:
            self.logger.add("DOUBLE_BLOCK_CANCELLED", "F01", "USER_CANCELLED")
            return

        test_registry = FileRegistry([
            {"id": "F01", "name": "archive_opale_613.txt", "state": "disponible"}
        ])
        self.logger.add("DOUBLE_BLOCK_TEST_STARTED", "F01", "REGISTRY_FILES=1 INITIAL_STATE=DISPONIBLE")
        first = test_registry.set_state("F01", "bloque")
        self.logger.add("BLOCK_ATTEMPT_1", "F01", first)
        second = test_registry.set_state("F01", "bloque")
        self.logger.add("BLOCK_ATTEMPT_2", "F01", second)
        blocked_after_second = test_registry.count_states()["bloque"]
        self.logger.add("DISTINCT_BLOCKED_AFTER_DOUBLE_ATTEMPT", "F01", str(blocked_after_second))
        restore = test_registry.set_state("F01", test_registry.initial_states["F01"])
        self.logger.add("RESTORE_AFTER_DOUBLE_BLOCK", "F01", restore)
        final_state = test_registry.get_file("F01")["state"]
        self.logger.add(
            "DOUBLE_BLOCK_TEST_RESULT", "F01",
            f"FIRST={first} SECOND={second} REGISTRY_FILES=1 DISTINCT_BLOCKED_AFTER_SECOND={blocked_after_second} "
            f"RESTORE={restore} FINAL={final_state} ACTIVE_SCENARIO_UNCHANGED={self.current_scenario}"
        )
        self.counter_var.set(
            "TEST COMPLÉMENTAIRE — DOUBLE BLOCK (REGISTRE ISOLÉ)\n\n"
            "Fichiers dans le registre de test : 1\n"
            f"1ère tentative : {first}\n"
            f"2ème tentative : {second}\n"
            f"Fichiers bloqués distincts après 2 tentatives : {blocked_after_second}\n"
            f"Restauration : {restore}\nÉtat final F01 : {final_state.upper()}\n\n"
            "Le scénario principal est resté inchangé."
        )
        self._refresh_views()
        self._save_log_silently()

    def _refresh_views(self):
        # Reload the common journal so User 1 events appear in this window too.
        self.logger.refresh()
        self.profile_text.configure(state="normal")
        self.profile_text.delete("1.0", "end")
        if self.profile_configured and self.profile_read_done:
            standard_categories = ("identifiants", "cookies", "historique")
            displayed = set()
            for category in standard_categories:
                present = category in self.profile
                values = self.profile.get(category, [])
                count = len(values) if isinstance(values, list) else 0
                status = f"{count} entrée(s)" if present else "ABSENTE — 0 entrée"
                self.profile_text.insert("end", f"{category.upper():18} {status}\n")
                displayed.add(category)
            for category, values in self.profile.items():
                if category in displayed:
                    continue
                count = len(values) if isinstance(values, list) else 0
                self.profile_text.insert("end", f"{str(category).upper():18} {count} entrée(s)\n")
        else:
            self.profile_text.insert("end", "Profil fictif chargé. Cliquez sur « Simuler lecture du profil » pour traiter les catégories et inscrire chaque résultat dans le journal. Aucun navigateur réel n'est consulté.")
        self.profile_text.configure(state="disabled")

        for row in self.tree.get_children():
            self.tree.delete(row)
        if self.registry is not None:
            counts = self.registry.count_states()
            self.counter_var.set(
                f"Espace: {self.current_scenario}\nFichiers: {len(self.registry.files)}\n"
                f"Disponibles: {counts['disponible']}\nBloqués: {counts['bloque']}\n"
                "Mode : registre en mémoire uniquement"
            ) if not self.counter_var.get().startswith(("AVANT", "APRÈS", "RESTAURATION", "TEST", "BLOCAGE DE LA SÉLECTION", "LECTURE DU PROFIL FICTIF", "ÉTAT INITIAL CONFIGURÉ", "ESPACE RÉINITIALISÉ", "SCÉNARIO CHARGÉ")) else None
            for file in self.registry.files:
                tag = "available" if file["state"] == "disponible" else "blocked"
                state_label = "DISPONIBLE" if file["state"] == "disponible" else "BLOQUÉ (SIMULÉ)"
                self.tree.insert("", "end", iid=str(file["id"]),
                                 values=(file["id"], file["name"], state_label), tags=(tag,))
        self._update_select_all_button_label()
        self.logger.refresh()
        self._update_journal_summary()
        if self.journal_window is not None and self.journal_window.winfo_exists():
            self._populate_journal_window()

    def _refresh_journal(self):
        self.logger.refresh()
        self._update_journal_summary()
        if self.journal_window is not None and self.journal_window.winfo_exists():
            self._populate_journal_window()

    def _read_journal_records(self):
        records = []
        journal_path = DEFAULT_JOURNAL_PATH
        try:
            with journal_path.open("r", encoding="utf-8") as stream:
                for line_number, raw_line in enumerate(stream, start=1):
                    raw_line = raw_line.strip()
                    if not raw_line:
                        continue
                    try:
                        record = json.loads(raw_line)
                    except json.JSONDecodeError:
                        records.append({
                            "timestamp": "—", "user": "SYSTEM", "action": "LIGNE_ILLISIBLE",
                            "identifier": f"Ligne {line_number}", "result": raw_line,
                        })
                        continue
                    if isinstance(record, dict):
                        records.append(record)
        except FileNotFoundError:
            pass
        except OSError as exc:
            messagebox.showerror("Erreur du journal", f"Impossible de lire le journal :\n{exc}", parent=self.root)
        return records

    def _update_journal_summary(self):
        records = self._read_journal_records()
        if self.journal_summary_var is not None:
            self.journal_summary_var.set(
                f"{len(records)} événement(s) enregistré(s) — journal commun aux Utilisateurs 1 et 2."
            )

    def open_journal_window(self):
        if self.journal_window is not None and self.journal_window.winfo_exists():
            self.journal_window.deiconify()
            self.journal_window.lift()
            self._populate_journal_window()
            return

        window = tk.Toplevel(self.root)
        self.journal_window = window
        window.title("Journal d'audit complet — Silent Execution")
        window.geometry("1200x760")
        window.minsize(900, 580)
        window.configure(bg=BG)
        window.transient(self.root)
        window.protocol("WM_DELETE_WINDOW", self.close_journal_window)

        header = tk.Frame(window, bg=BG)
        header.pack(fill="x", padx=22, pady=(18, 10))
        tk.Label(header, text="JOURNAL D'AUDIT", bg=BG, fg=TEXT,
                 font=("Segoe UI", 19, "bold")).pack(anchor="w")
        tk.Label(header, text="Chronologie complète des deux applications : date, utilisateur, action, fichier et résultat.",
                 bg=BG, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", pady=(3, 0))

        summary = tk.Frame(window, bg=PANEL, highlightbackground=BORDER, highlightthickness=1)
        summary.pack(fill="x", padx=22, pady=(0, 10))
        self.journal_window_summary = tk.StringVar(value="Chargement du journal...")
        tk.Label(summary, textvariable=self.journal_window_summary, bg=PANEL, fg=CYAN,
                 font=("Segoe UI", 10, "bold"), padx=13, pady=10).pack(anchor="w")

        table_panel = tk.Frame(window, bg=PANEL, highlightbackground=BORDER, highlightthickness=1)
        table_panel.pack(fill="both", expand=True, padx=22, pady=(0, 10))
        table_wrap = tk.Frame(table_panel, bg=PANEL)
        table_wrap.pack(fill="both", expand=True, padx=10, pady=10)
        columns = ("timestamp", "user", "action", "identifier", "result")
        self.journal_tree = ttk.Treeview(table_wrap, columns=columns, show="headings", selectmode="browse")
        headings = {
            "timestamp": ("DATE / HEURE", 180),
            "user": ("UTILISATEUR", 125),
            "action": ("ACTION", 220),
            "identifier": ("FICHIER / CIBLE", 205),
            "result": ("RÉSULTAT", 410),
        }
        for column, (heading, width) in headings.items():
            self.journal_tree.heading(column, text=heading)
            self.journal_tree.column(column, width=width, minwidth=100, anchor="w",
                                     stretch=(column == "result"))
        self.journal_tree.tag_configure("success", foreground=GREEN)
        self.journal_tree.tag_configure("warning", foreground=ORANGE)
        self.journal_tree.tag_configure("danger", foreground=RED)
        yscroll = ttk.Scrollbar(table_wrap, orient="vertical", command=self.journal_tree.yview)
        xscroll = ttk.Scrollbar(table_wrap, orient="horizontal", command=self.journal_tree.xview)
        self.journal_tree.configure(yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)
        self.journal_tree.grid(row=0, column=0, sticky="nsew")
        yscroll.grid(row=0, column=1, sticky="ns")
        xscroll.grid(row=1, column=0, sticky="ew")
        table_wrap.grid_rowconfigure(0, weight=1)
        table_wrap.grid_columnconfigure(0, weight=1)
        self.journal_tree.bind("<<TreeviewSelect>>", self._show_journal_event_details)

        detail_panel = tk.Frame(window, bg=PANEL, highlightbackground=BORDER, highlightthickness=1)
        detail_panel.pack(fill="x", padx=22, pady=(0, 10))
        tk.Label(detail_panel, text="DÉTAIL DE L'ÉVÉNEMENT SÉLECTIONNÉ", bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=12, pady=(8, 3))
        self.journal_detail = tk.Text(detail_panel, height=3, bg="#08101d", fg="#c5d6ea",
                                      relief="flat", font=("Consolas", 9), wrap="word")
        self.journal_detail.pack(fill="x", padx=12, pady=(0, 10))
        self.journal_detail.insert("1.0", "Sélectionnez une ligne pour afficher le résultat complet.")
        self.journal_detail.configure(state="disabled")

        footer = tk.Frame(window, bg=BG)
        footer.pack(fill="x", padx=22, pady=(0, 16))
        ttk.Button(footer, text="Actualiser", command=self._populate_journal_window).pack(side="left")
        ttk.Button(footer, text="Exporter en TXT", style="Accent.TButton",
                   command=lambda: self.save_log(parent=window)).pack(side="left", padx=8)
        ttk.Button(footer, text="Fermer", command=self.close_journal_window).pack(side="right")
        self._populate_journal_window()

    def _populate_journal_window(self):
        if self.journal_window is None or not self.journal_window.winfo_exists() or self.journal_tree is None:
            return
        for item in self.journal_tree.get_children():
            self.journal_tree.delete(item)
        records = self._read_journal_records()
        for index, record in enumerate(records):
            timestamp = str(record.get("timestamp", "—"))
            user = str(record.get("user", "—"))
            action = str(record.get("action", "—"))
            identifier = str(record.get("identifier", "—"))
            result = str(record.get("result", ""))
            searchable = f"{action} {result}".upper()
            tag = "danger" if ("ERROR" in searchable or "DENIED" in searchable) else (
                "warning" if ("ALREADY" in searchable or "CANCEL" in searchable or "ABSENT" in searchable)
                else "success" if ("SUCCESS" in searchable or "GRANTED" in searchable) else ""
            )
            tags = (tag,) if tag else ()
            self.journal_tree.insert("", "end", iid=f"event-{index}",
                                     values=(timestamp, user, action, identifier, result), tags=tags)
        total = len(records)
        self.journal_window_summary.set(
            f"{total} événement(s) • {sum(1 for r in records if r.get('user') == 'utilisateur1')} action(s) User 1 • "
            f"{sum(1 for r in records if r.get('user') == 'utilisateur2')} action(s) User 2"
        )
        if records:
            last = f"event-{len(records) - 1}"
            self.journal_tree.selection_set(last)
            self.journal_tree.see(last)
            self._show_journal_event_details()

    def _show_journal_event_details(self, _event=None):
        if self.journal_tree is None or self.journal_detail is None:
            return
        selection = self.journal_tree.selection()
        if not selection:
            return
        values = self.journal_tree.item(selection[0], "values")
        detail = (
            f"Date / heure : {values[0]}\nUtilisateur : {values[1]}\nAction : {values[2]}\n"
            f"Fichier / cible : {values[3]}\nRésultat complet : {values[4]}"
        )
        self.journal_detail.configure(state="normal")
        self.journal_detail.delete("1.0", "end")
        self.journal_detail.insert("1.0", detail)
        self.journal_detail.configure(state="disabled")

    def close_journal_window(self):
        if self.journal_window is not None and self.journal_window.winfo_exists():
            self.journal_window.destroy()
        self.journal_window = None
        self.journal_tree = None
        self.journal_detail = None

    def _save_log_silently(self):
        LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        self.logger.save(LOG_PATH)

    def save_log(self, parent=None):
        self._save_log_silently()
        messagebox.showinfo("Journal exporté", f"Journal enregistré dans :\n{LOG_PATH}",
                            parent=parent or self.root)

    def close(self):
        self.logger.add("OPERATOR_APP_CLOSED", "UTILISATEUR2", "SUCCESS — IN_MEMORY_STATE_DISCARDED")
        self._save_log_silently()
        if self.journal_window is not None and self.journal_window.winfo_exists():
            self.journal_window.destroy()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = OperatorConsoleApp(root)
    root.mainloop()
