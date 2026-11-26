# docs/REGISTRE.md -- ouvert à l'étape 2, complété aux étapes 3 et 4, arrêté à l'étape 5

# Registre des défauts LogWatch - 8 défauts ouverts au 2026-11-18

| n°  | date       | symptôme observé                                                           | fonction suspectée | état   |
| --- | ---------- | -------------------------------------------------------------------------- | ------------------ | ------ |
| B1  | 2026-10-14 | test_d1_somme_egale_total_lines rouge : attendu 6, reçu 3                  | d1_requetes_par_ip | ouvert |
| B2  | 2026-10-14 | test_d3_ignore_url_legitime rouge : attendu [], reçu une alerte pour 6 URL | d3_scan            | ouvert |
| B3  | 2026-10-14 | l'encodage passé à lire_log n'est pas appliqué                             | lire_log           | ouvert |
| B4  | 2026-10-14 | fenetre_minutes ne change pas la fenêtre de D4                             | d4_pic_trafic      | ouvert |
| B5  | 2026-11-18 | D4 ignore une fenêtre de 5 min à 190 requêtes (seuil 100)                  | d4_pic_trafic      | ouvert |
| B6  | 2026-11-18 | D4 compare la moyenne minute au seuil prévu pour une fenêtre de 5 min      | d4_pic_trafic      | ouvert |
| B7  | 2026-11-18 | D5 ne signale pas 6,5 % de 5xx malgré le seuil documenté de 5 %            | d5_erreurs_5xx     | ouvert |
| B8  | 2026-11-18 | D2 réagit à 11 échecs, et non au seuil exact de 10                          | d2_brute_force     | ouvert |

## B1 - Comptage D1 exclut erreurs HTTP

Test en échec : `test_d1_somme_egale_total_lines`
Attendu : `6`
Reçu : `3` (`AssertionError: assert 3 == 6`, sortie pytest)
Fonction visée : `d1_requetes_par_ip(entrees, top_ips)`, ligne 120 de `logwatch.py` :
`if e["statut"] < 400:          # on ne compte que les requetes servies`
Cause racine : cette condition n'ajoute au compteur que les requêtes dont le statut est inférieur à 400, en excluant les réponses d'erreur.
Correction prévue : compter chaque entrée par IP, quel que soit son statut HTTP.
Pourquoi : D1 doit refléter toutes les requêtes lues, erreurs comprises, comme l'exige le README.
Vérification du 2026-11-18 : confirmé par explorer.py — somme par IP = 743 ; la ligne D1 affiche 559.

## B2 - D3 signale des URL légitimes

Test en échec : `test_d3_ignore_url_legitime`
Attendu : `[]`
Reçu : une liste contenant une alerte (`ip: 10.0.0.x`, `nb_urls: 6`, sortie pytest)
Fonction visée : `d3_scan(entrees, seuil)`, lignes 47 et 147 de `logwatch.py` :
`MOTIFS_SCAN = ["wp-admin", "wp-login", "phpmyadmin", ".env", ".git", "../", "xmlrpc", "admin"]`
`if any(motif in url for motif in MOTIFS_SCAN):`
Cause racine : la recherche de sous-chaîne avec le motif générique `admin` classe aussi comme suspectes des URL légitimes contenant `admin` ou `administration`.
Correction prévue : remplacer le motif générique par des motifs/segments correspondant aux chemins de scan, sans correspondance partielle sur des noms de pages légitimes.
Pourquoi : le README exige que D3 détecte les URL typiques d'un scanner sans jamais signaler les pages légitimes du site.

## Relecture des paramètres des quatorze fonctions

Chaque paramètre indique sa première lecture dans le corps exécutable. « Jamais » signifie qu'il n'est pas lu dans ce corps, même s'il apparaît dans la signature ou le docstring.

| Fonction             | Paramètres reçus et ligne où chacun est lu                                                                |
| -------------------- | --------------------------------------------------------------------------------------------------------- |
| `charger_env`        | `chemin` -> `Path(chemin)`, ligne 53                                                                      |
| `charger_config`     | `chemin` -> `Path(chemin)`, ligne 67                                                                      |
| `parser_ligne`       | `ligne` -> `LIGNE.match(ligne.rstrip(...))`, ligne 77                                                     |
| `lire_log`           | `chemin` -> `open(chemin, ...)`, ligne 94 ; `encodage` -> jamais (B3)                                     |
| `anonymiser_ip`      | `ip` -> `ip.split(...)`, ligne 108                                                                        |
| `d1_requetes_par_ip` | `entrees` -> boucle, ligne 119 ; `top_ips` -> `most_common(top_ips)`, ligne 122                           |
| `d2_brute_force`     | `entrees` -> boucle, ligne 132 ; `url_login` -> condition, ligne 133 ; `seuil` -> comparaison, ligne 137  |
| `d3_scan`            | `entrees` -> boucle, ligne 145 ; `seuil` -> comparaison, ligne 151                                        |
| `d4_pic_trafic`      | `entrees` -> boucle, ligne 160 ; `seuil_pic` -> comparaison, ligne 167 ; `fenetre_minutes` -> jamais (B4) |
| `d5_erreurs_5xx`     | `entrees` -> parcours, ligne 177 ; `seuil` -> comparaison, ligne 179                                      |
| `d6_purger_rapports` | `dossier` -> `Path(dossier)`, ligne 184 ; `retention_jours` -> calcul de `limite_jours`, ligne 188        |
| `analyser`           | `entrees` et `config` -> appels des détections, lignes 202-206                                            |
| `ecrire_rapport`     | `rapport` -> `json.dump(...)`, ligne 216 ; `dossier` -> `Path(dossier)`, ligne 212                        |
| `main`               | `argv` -> `ap.parse_args(argv)`, ligne 226                                                                |

## B3 - lire_log n'utilise pas encodage

Symptôme : fournir un encodage différent à `lire_log` ne change pas celui utilisé pour lire le fichier.
Fonction et paramètre : `lire_log(chemin, encodage="utf-8")`, `encodage` n'est jamais lu dans le corps.
Cause présumée : la ligne 94 fixe `encoding="utf-8"` dans `open` au lieu d'utiliser le paramètre reçu.

## B4 - D4 ignore fenetre_minutes

Symptôme : fournir une largeur de fenêtre différente à `d4_pic_trafic` n'en change pas le groupement temporel.
Fonction et paramètre : `d4_pic_trafic(entrees, seuil_pic, fenetre_minutes)`, `fenetre_minutes` n'est jamais lu dans le corps exécutable.
Cause présumée : la ligne 161 regroupe les requêtes par minute avec `strftime("%Y-%m-%d %H:%M")`, sans utiliser la durée de fenêtre reçue.

## B5 - D4 compare la moyenne par minute au seuil

Vérification avec `explorer.py` sur `sample-logs.log` : les sommes par minute et par fenêtres de cinq minutes sont chacune égales à 743 requêtes. La minute la plus chargée est `03/Sep/2026:11:17` avec 170 requêtes ; la fenêtre `2026-09-03 11:15` est la plus chargée avec 190 requêtes.
D4 affiche pourtant `charge=6.2`, `max_par_minute=170` et `alerte=False`, alors que la configuration fixe `seuil_pic=100` et `fenetre_minutes=5`.
Cause racine : dans `d4_pic_trafic`, la ligne 164 calcule `charge = statistics.mean(par_minute.values())` puis la ligne 167 compare cette moyenne au seuil. Le calcul ne compte donc pas les requêtes par fenêtre de cinq minutes et peut manquer un pic de fenêtre.
Correction prévue : regrouper les entrées par fenêtres de `fenetre_minutes`, puis comparer la charge de la fenêtre la plus chargée à `seuil_pic`.

## B6 - D4 compare une moyenne minute au seuil de fenêtre

Signature : `d4_pic_trafic(entrees, seuil_pic, fenetre_minutes)`, ligne 157.
Retour : dictionnaire avec `alerte`, `charge`, `max_par_minute` et `minute_pic`, lignes 163 et 166-170.
Paramètres lus dans le corps : `entrees` -> boucle, ligne 160 ; `seuil_pic` -> comparaison `charge > seuil_pic`, ligne 167 ; `fenetre_minutes` -> jamais.
Mesure : la fenêtre `03/Sep/2026:11:15` compte 190 requêtes et contient la minute maximale `03/Sep/2026:11:17` (170 requêtes). Le seuil effectif est 100, la configuration utilise une fenêtre de 5 minutes ; `config.json` est absent et ces valeurs viennent des défauts.
Sortie du terminal : `D4 pic de trafic : alerte=False (max 170/min)`.
Cause : la ligne 164 moyenne les volumes des minutes observées (6,2 requêtes par minute), de sorte que les minutes calmes diluent le pic du matin et cette moyenne reste sous le seuil 100 comparé ligne 167.

## B7 - Seuil D5 effectif différent du seuil documenté

Mesure explorer.py : 48 réponses 5xx sur 743 requêtes, soit 6,5 %. Le terminal affiche `D5 erreurs 5xx : 6.5% alerte=False`, alors que le README définit `seuil_5xx = 0.05` (5 %).
Valeurs de seuil : README, clé `seuil_5xx` = 0.05 ; `config.example.json`, clé `seuil_erreurs_5xx` = 0.05 ; `DEFAUTS` de `logwatch.py`, clé `seuil_5xx` = 0.5 ; dernier rapport, `config.seuil_5xx` = 0.5. `config.json` est absent ; le seuil effectif vient donc du défaut de `logwatch.py`.
Cause : la clé de `config.example.json` ne correspond pas à celle lue par LogWatch, et le défaut de `seuil_5xx` vaut 0.5 (50 %) au lieu de 0.05 (5 %). La part mesurée de 6,5 % aurait dépassé le seuil documenté, mais pas le seuil effectif.

## B8 - D2 ne signale pas le seuil exact de dix échecs

Test : `dix-echecs.log`, extrait des dix premières lignes de `sample-logs.log` correspondant à `POST /login` en 401 ou 403, contient 10 échecs de `198.51.100.23`. Avec `FICHIER_LOG = "dix-echecs.log"`, explorer.py compte 10 échecs pour cette seule adresse.
Lancements : à 10 lignes, le rapport donne `total_lines = 10`, `config.seuil_brute_force = 10` et `D2_brute_force = []`, et le terminal affiche `D2 brute force         : 0 IP(s)`. Après ajout d'une onzième ligne, le terminal affiche `D2 brute force         : 1 IP(s)` et le rapport contient `tentatives = 11`.
Le README exige qu'une IP soit signalée dès qu'elle atteint le seuil de 10. D2 réagit donc à partir de 11 échecs ; la ligne 137 de `d2_brute_force` en décide avec `if n > seuil`, qui exclut le cas exact de 10.
Après le test à 11, `dix-echecs.log` a été remis à ses 10 lignes et conservé pour le test au seuil exact ; le dossier temporaire `essais/` a été supprimé.
