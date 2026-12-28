# GUIDE CODE — SILENT EXECUTION (ARABIZI)

## 1. El fekra el 3amma

El projet fih zouz applications:

- `calculator_app.py`: Application 1, calculatrice mta3 User 1. Ki ya3mel calcul s7i7, yeb3ath signal lel Application 2.
- `operator_app.py`: Application 2, console mta3 User 2. T5alli l'opérateur y5tar scénario, y9ra profil navigateur fictif, ysimuli incident ransomware w yrajja3 les états.

**Mouhem barcha:** les fichiers fictifs w les états mte3hom mawjoudin fi mémoire Python bark. Ma fama 7atta fichier réel yet7al, yetbloqua, yetchiffra wala yetbaddel.

## 2. Les scénarios

Fi dossier `scenarios/` fama zouz fichiers JSON:

- `scenario_1.json`: Profil complet: 3 identifiants, 4 cookies, 5 historiques. F01 à F04 disponibles.
- `scenario_2.json`: Historique absent: 2 identifiants, 3 cookies, w F02 déjà bloqué au départ.

`scenarios.py` ya9ra les données de configuration JSON. Ba3d `operator_app.py` ya3mel `FileRegistry(data["files"])` w y7ot les états fi mémoire.

`archive_opale_613.txt` esm fictif mta3 F01. El programme ma ya3melch fichier b esm hedha.

## 3. `calculator_app.py` w `calculator.py`

`calculator.py` ya7seb les opérations mathématiques b AST whitelist (addition, soustraction, multiplication, division, parenthèses). Ma yesta3melch `eval()` libre.

Ki User 1 yenzel `=` w el expression s7i7a, `_on_calculation()` fi `calculator_app.py`:

1. Tesajjel expression w résultat fi journal.
2. Ta3ayet `mark_calculation()` fi `shared_session.py`.
3. L'Application 2 ta9ra signal w tfata7 les actions mta3 simulation.

El calculatrice ma fihech importation fichiers.

## 4. `operator_app.py`

El fonctions el mohema:

- `_poll_calculator()`: yet3a9eb signal mta3 calculatrice.
- `load_selected_scenario()` / `_load_scenario_file()`: ya9raw scénario JSON w y7adthou registre en mémoire.
- `configure_profile_dialog()`: ya5alli User 2 yconfiguri nombres fictifs.
- `simulate_profile_read()`: y3addi 3al catégories, y7seb nombre d'entrées w yekteb résultat fi journal. Ken catégorie mawjoudach, yekteb `PROFILE_CATEGORY_ABSENT`.
- `run_simulation()`: ya5ou compteurs 9bal w ba3d, w ybadal les états des fichiers fictifs.
- `block_selected_files()`: ybadal états sélectionnés bark.
- `restore_selected_files()` / `restore_files()`: yraj3ou fichiers lel état initial du scénario.
- `toggle_select_all_files()`: yselecti les lignes lkol wala yfasakh sélection.
- `double_block_selected()`: ya3mel zouz tentatives BLOCK 3al nafs F01, ba3d RESTORE.
- `open_journal_window()`: ywarri chronologie détaillée w export TXT.

## 5. `registry.py`

`FileRegistry` houwa coeur mta3 l'état:

- ID fictif.
- Nom fictif.
- État: `disponible` wala `bloque`.
- État initial mta3 scénario.

`set_state(file_id, "bloque")`:

- Ken l'état `disponible`: yetbaddel l'état l `bloque` w يرجع `SUCCESS`.
- Ken deja `bloque`: يرجع `ALREADY_BLOQUE`, w ma y7sebch changement jdid.

`set_state(file_id, "disponible")` يرجع l'état disponible. Kol chay fi mémoire, ma fama 7atta interaction m3a filesystem.

## 6. `simulator.py`

`block_available_files()` y3addi 3al fichiers fictifs w y7awel ybadal kol état l `bloque`. `restore_blocked_files()` yrajja3 kol entrée lel état initial mta3 scénario. Kol transition tetkteb fi journal.

## 7. `browser_profile.py`

`build_fictitious_profile()` ykawwen listes inventées: `identifiants`, `cookies`, `historique`. Ma ya9rach Chrome wala ay navigateur réel.

## 8. `logger_system.py`

`EventLogger.add()` yekteb event fih:

- timestamp bel date w wa9t + timezone;
- user;
- action;
- identifier;
- result.

Les deux applications yesta3mlou `logs/shared_journal.jsonl`, donc les opérations mta3 User 1 w User 2 yodh'hrou fi journal wa7ed.

## 9. Double BLOCK

F01 yabda disponible:

1. Première tentative: `SUCCESS`, fichier bloqué distinct = 1.
2. Deuxième tentative 3al nafs F01: `ALREADY_BLOQUE`, compteur mazal = 1.
3. RESTORE: F01 يرجع disponible, compteur = 0.

El compteur y7seb fichiers distincts, moch nombre tentatives. Hatha howa critère elli prof y7eb ychoufou.

## 10. Démarrer et tester

```powershell
python main.py
python -m unittest discover -s tests -v
```

Fi vidéo, ورّي calcul User 1, chargement scénario, lecture profil, compteurs avant/après, restauration, journal, w Double BLOCK.
