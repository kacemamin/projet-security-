# Silent Execution — Mini-projet P4

**Simulation d’un rançongiciel sur des données entièrement fictives et conservées en mémoire.**

## 1. Objectif et périmètre

Le programme illustre les effets d’un incident de type rançongiciel sans exécuter de malware et sans toucher aux données de l’ordinateur. Les fichiers, leurs identifiants et leurs états sont des objets Python conservés dans un registre en mémoire.

- Aucun vrai navigateur n’est lu.
- Aucun fichier utilisateur n’est utilisé comme cible : aucun document personnel n’est ouvert, verrouillé, renommé, chiffré, supprimé ou modifié.
- Seuls les fichiers JSON de scénario sont lus et le journal d’audit est écrit sur disque ; ils ne sont pas des cibles de la simulation.
- Le profil navigateur (identifiants, cookies et historique) est inventé.
- Les états `disponible` et `bloque` ne sont que des valeurs en mémoire. Ils disparaissent à la fermeture de l’application ou au chargement d’un nouveau scénario.

## 2. Organisation des deux applications

### Application 1 — Utilisateur 1

Une calculatrice Python fonctionnelle (`+`, `−`, `×`, `÷`, parenthèses, effacement). Chaque calcul réussi est enregistré dans le journal et signale l’activité à l’application 2. L’interface ne comporte aucun importateur ni gestionnaire de fichiers.

### Application 2 — Utilisateur 2

La console opérateur permet de :

- choisir l’un des deux scénarios JSON ;
- simuler la lecture du profil fictif et afficher les catégories traitées et leurs nombres d’entrées ;
- consulter le registre des fichiers fictifs ;
- lancer la simulation complète ou bloquer une sélection ;
- restaurer la sélection ou revenir à l’état initial du scénario ;
- sélectionner/désélectionner toutes les lignes ;
- rejouer le test officiel de deux tentatives `BLOCK` sur le même F01 ;
- consulter et exporter le journal d’audit.

## 3. Scénarios fournis

Les scénarios sont chargés depuis `scenarios/` et les états sont copiés dans le registre en mémoire.

| Scénario | Profil fictif | Registre initial |
|---|---|---|
| `scenario_1.json` — Profil complet | 3 identifiants, 4 cookies, 5 historiques (12 entrées) | F01 à F04 disponibles |
| `scenario_2.json` — Historique absent | 2 identifiants, 3 cookies, catégorie Historique absente | F01 disponible, F02 bloqué, F03 disponible |

Le fichier `archive_opale_613.txt` est un **nom fictif** utilisé pour l’identifiant F01 dans le scénario, conformément à l’exemple du sujet. Aucun fichier portant ce nom n’est créé sur le disque.

## 4. Prérequis et lancement

- Python 3.10 ou version plus récente.
- Tkinter (inclus dans l’installation Python standard sur Windows).
- Aucune bibliothèque externe n’est nécessaire.

Lancer les deux applications depuis le dossier du projet :

```powershell
python main.py
```

Ou double-cliquer sur `LANCER.bat`. Il est aussi possible de lancer séparément `calculator_app.py` et `operator_app.py`.

## 5. Déroulement de la démonstration

1. Lancer `main.py` et ouvrir les deux applications.
2. Dans l’application 1, effectuer un calcul réussi, par exemple `25 × 4 = 100`.
3. Dans l’application 2, vérifier l’apparition du statut `AUTORISATION ACTIVE`.
4. Choisir `Scénario 1 — Profil complet`, puis cliquer sur `Charger scénario`.
5. Cliquer sur `Simuler lecture du profil` : le résultat attendu est 3 identifiants, 4 cookies, 5 historiques, soit 12 entrées traitées.
6. Cliquer sur `Lancer la simulation`. Le compteur avant/après et les changements d’état s’affichent.
7. Cliquer sur `Outils de test` → `Restaurer toutes les entrées à leur état initial` ou utiliser `Restaurer sélection`.
8. Observer la chronologie dans `Voir le journal complet`.

## 6. Validation — scénario inédit avec une catégorie absente

1. Choisir `Scénario 2 — Historique absent` puis `Charger scénario`.
2. Cliquer sur `Simuler lecture du profil`.
3. Résultat attendu : Identifiants = 2 ; Cookies = 3 ; Historique = `ABSENTE — 0 entrée` ; total = 5.
4. Lancer la simulation complète.
5. Résultats attendus : F01 = `SUCCESS`, F02 = `ALREADY_BLOQUE`, F03 = `SUCCESS` ; il y a 3 fichiers bloqués distincts à la fin, mais seulement 2 transitions d’état pendant cette exécution.
6. Restaurer les états initiaux. F01 et F03 redeviennent disponibles ; F02 reste bloqué car il était déjà bloqué au départ du scénario.
7. Vérifier dans le journal les entrées `PROFILE_CATEGORY_ABSENT`, `BLOCK` et `RESTORE` correspondantes.

## 7. Vérification complémentaire — Double BLOCK sur F01

Charger l’un des scénarios et sélectionner uniquement F01. Dans `Outils de test`, lancer `Double BLOCK sur le fichier F01 sélectionné`. Le programme exécute ce contrôle dans un registre temporaire en mémoire qui contient exactement un seul fichier fictif (F01). Le scénario principal reste inchangé.

| Événement | Résultat | Nombre de fichiers bloqués distincts |
|---|---|---:|
| Départ | F01 disponible | 0 |
| Première tentative BLOCK | `SUCCESS` | 1 |
| Deuxième tentative sur le même F01 | `ALREADY_BLOQUE` | 1 |
| RESTORE | `SUCCESS` | 0 |

Deux tentatives ne représentent pas deux fichiers. Le compteur porte sur les identifiants distincts dont l’état est `bloque`.

## 8. Journal d’audit

Le journal commun est `logs/shared_journal.jsonl`. Chaque événement comporte :

- l’heure locale avec fuseau ;
- l’utilisateur (`utilisateur1`, `utilisateur2` ou système) ;
- l’action ;
- l’identifiant fictif ou la cible ;
- le résultat.

Dans l’application 2, `Voir le journal complet` ouvre une fenêtre dédiée avec les colonnes Date/heure, Utilisateur, Action, Fichier/Cible et Résultat. Le bouton d’export crée `logs/operator_journal.txt`. Un exemple de journal est fourni dans `logs/example_log.txt`.

Événements importants : `CALCULATION`, `SCENARIO_LOADED`, `PROFILE_CATEGORY_PROCESSED`, `PROFILE_CATEGORY_ABSENT`, `PROFILE_READ_COMPLETE`, `BLOCK`, `INCIDENT_SUMMARY`, `RESTORE`, `RESTORE_SUMMARY`, `BLOCK_ATTEMPT_1`, `BLOCK_ATTEMPT_2` et `DOUBLE_BLOCK_TEST_RESULT`.

## 9. Tests automatisés

Depuis PowerShell ou un terminal ouvert dans le dossier `SilentExecution` :

```powershell
python -m unittest discover -s tests -v
```

Les tests vérifient le calcul, le signal entre les applications, les deux scénarios, les transitions d’état, le compteur de fichiers distincts, la restauration et le fait qu’aucun fichier physique n’est manipulé.

## 10. Arborescence principale

```text
SilentExecution/
├── main.py
├── calculator_app.py
├── operator_app.py
├── calculator.py
├── browser_profile.py
├── shared_session.py
├── registry.py
├── simulator.py
├── scenarios.py
├── scenarios/
│   ├── scenario_1.json
│   └── scenario_2.json
├── logs/
│   ├── shared_journal.jsonl
│   └── example_log.txt
├── runtime/
└── tests/
```

## 11. Auteurs et aide extérieure

- Étudiant 1 : [Nom et prénom]
- Étudiant 2 : [Nom et prénom, si binôme]

**Aide extérieure déclarée :** utilisation d’un assistant IA conversationnel (ChatGPT) pour la revue des exigences, la relecture, le débogage et l’amélioration de la documentation. L’équipe doit vérifier le fonctionnement du programme et être capable d’expliquer chaque partie du code.

Projet de cybersécurité — Silent Execution, ESSTHS, 2026–2027.
