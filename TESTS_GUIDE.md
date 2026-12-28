# Guide pratique — démonstration et validation P4

## Démarrage commun

1. Lancer `LANCER.bat` ou exécuter `python main.py`.
2. Les deux fenêtres apparaissent : calculatrice User 1 et console User 2.
3. Dans User 1, effectuer un calcul valide, par exemple `25 × 4 = 100`.
4. Vérifier que User 2 affiche `AUTORISATION ACTIVE`.
5. Dans User 2, choisir un scénario puis cliquer `Charger scénario`.

Tous les fichiers affichés sont fictifs. Les données et états sont gardés dans un registre Python en mémoire. Aucun vrai fichier n'est ouvert ni modifié.

## Test 1 — profil complet et quatre fichiers disponibles

1. Charger `Scénario 1 — Profil complet`.
2. Cliquer `Simuler lecture du profil`.
3. Vérifier : Identifiants = 3, Cookies = 4, Historique = 5, Total = 12.
4. Vérifier que F01, F02, F03 et F04 sont `DISPONIBLE`.
5. Cliquer `Lancer la simulation` et confirmer.
6. Résultat attendu : avant = 4 disponibles / 0 bloqué ; après = 0 disponible / 4 bloqués ; changements d'état = 4.
7. Ouvrir le journal et vérifier qu'une entrée `BLOCK` existe pour chaque ID.
8. Dans `Outils de test`, lancer `Restaurer toutes les entrées à leur état initial`.
9. Vérifier que les quatre états reviennent à `DISPONIBLE` et que les événements `RESTORE` sont journalisés.

## Test 2 — catégorie Historique absente

1. Charger `Scénario 2 — Historique absent`.
2. Cliquer `Simuler lecture du profil`.
3. Vérifier : Identifiants = 2 ; Cookies = 3 ; Historique = ABSENTE — 0 ; Total = 5.
4. Vérifier les états initiaux : F01 disponible, F02 bloqué, F03 disponible.
5. Cliquer `Lancer la simulation`.
6. Résultats attendus : F01 = `SUCCESS`, F02 = `ALREADY_BLOQUE`, F03 = `SUCCESS` ; 3 fichiers bloqués distincts au total, 2 changements d'état.
7. Restaurer tous les états initiaux. F01 et F03 redeviennent disponibles ; F02 reste bloqué.
8. Vérifier les événements du profil absent, des transitions BLOCK et de RESTORE dans le journal.

## Test 3 — Double BLOCK sur le même F01

1. Charger l’un des scénarios et sélectionner uniquement F01 dans le tableau.
2. Ouvrir `Outils de test` puis `Double BLOCK sur le fichier F01 sélectionné`.
3. Confirmer le test. L’application crée un registre de test isolé qui contient un seul fichier fictif F01 ; le scénario principal n’est pas modifié.

| Étape | Résultat attendu | Fichiers bloqués distincts |
|---|---|---:|
| Départ | `DISPONIBLE` | 0 |
| 1er BLOCK | `SUCCESS` | 1 |
| 2e BLOCK sur le même ID | `ALREADY_BLOQUE` | 1 |
| RESTORE | `SUCCESS` | 0 |

Le test se termine automatiquement par la restauration de F01. Le journal doit contenir `BLOCK_ATTEMPT_1`, `BLOCK_ATTEMPT_2`, `RESTORE_AFTER_DOUBLE_BLOCK` et `DOUBLE_BLOCK_TEST_RESULT`.

## Journal

Dans User 2, cliquer `Voir le journal complet`. Vérifier l'heure, l'action, l'ID et le résultat. Le bouton `Exporter en TXT` crée `logs/operator_journal.txt`.

## Tests automatisés

```powershell
python -m unittest discover -s tests -v
```

Les tests couvrent les deux scénarios et les règles des compteurs. Ils vérifient également que la simulation ne touche pas aux fichiers physiques.
