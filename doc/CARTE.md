# docs/CARTE.md -- gabarit de départ, amendé à l'étape 4

# Carte LogWatch v0 - v1 du AAAA-MM-JJ (étape 1)

## Entrées et sorties

lit : ... (et qui décide du chemin : l'option, .env, ou la valeur par défaut)
écrit : ...
supprime : ...

## Les fonctions, dans l'ordre du fichier

Les quatorze lignes se generent, depuis logwatch/ :
Select-String -Path logwatch.py -Pattern '^def ' |
ForEach-Object { "| " + $\_.Line.Substring(4).TrimEnd(':') + " | |" }
Coller le resultat sous l'en-tete, puis remplir la seule colonne rend.
| fonction | rend |
|-----------------------------------|-----------------------------------------------|
| charger_env(chemin=".env") | elle mets les variables d'env dans l'OS sans les écrire dans le code |
|charger_config(chemin) | change le fichier config.json avec la constate au debut de la def
| parser_ligne(ligne) | un dictionnaire à onze clés, ou None si la ligne n'a pas la forme attendue |
| lire_log(chemin, encodage="utf-8") | compte le nombre de ligne lu et ignorées lors de l'éxécution de PARCE_Ligne
| anonymiser_ip(ip) | Masque le dernier octet d'une IPv4 : 203.0.113.7 -> 203.0.113.x (RGPD)
| d1_requetes_par_ip(entrees, top_ips) |
| d2_brute_force(entrees, url_login, seuil) |
| d3_scan(entrees, seuil) |
| d4_pic_trafic(entrees, seuil_pic, fenetre_minutes) |
| d5_erreurs_5xx(entrees, seuil) |
| d6_purger_rapports(dossier, retention_jours) |
| analyser(entrees, config) |
| ecrire_rapport(rapport, dossier) |
| main |

## Les détections annoncées par le README (question 7)

| détection | fonction                                           | ce que le README lui demande (seuil, unité, « dès que » / « au moins » / « au-delà ») |
| --------- | -------------------------------------------------- | ------------------------------------------------------------------------------------- |
| D1        | d1_requetes_par_ip(entrees, top_ips)               | dès que                                                                               |
| D2        | d2_brute_force(entrees, url_login, seuil)          | dès que                                                                               |
| D3        | d3_scan(entrees, seuil)                            | au moins                                                                              |
| D4        | d4_pic_trafic(entrees, seuil_pic, fenetre_minutes) | au-delà                                                                               |
| D5        | d5_erreurs_5xx(entrees, seuil)                     | au-delà                                                                               |
| D6        | d6_purger_rapports(dossier, retention_jours)       | dès que                                                                               |

## Points opaques (question 8)

- ligne NN : que vaut ... quand ... ?

## Fiches des deux échecs pytest (questions 2 et 3)

### D1 - `test_d1_somme_egale_total_lines`

- Fonction importée et testée : `d1_requetes_par_ip(entrees, top_ips)`.
- Assertion pytest : `AssertionError: assert 3 == 6` ; attendu `6`, reçu `3`.
- `logwatch.py`, ligne 120 : `if e["statut"] < 400:          # on ne compte que les requetes servies`
- Ce que fait la ligne 120 : elle n'ajoute une requête au compteur que si son statut est inférieur à 400, et écarte donc les réponses 401, 404 et 500 du test.
- Ce que le README attend : D1 compte toutes les requêtes, quel que soit leur code de réponse, pour que la somme égale `total_lines`.

### D3 - `test_d3_ignore_url_legitime`

- Fonction importée et testée : `d3_scan(entrees, seuil)`.
- Assertion pytest : attendu `[]`, reçu une liste contenant une alerte (`ip: 10.0.0.x`, `nb_urls: 6`) avec les six URL légitimes testées.
- `logwatch.py`, ligne 47 : `MOTIFS_SCAN = ["wp-admin", "wp-login", "phpmyadmin", ".env", ".git", "../", "xmlrpc", "admin"]`
- `logwatch.py`, ligne 147 : `if any(motif in url for motif in MOTIFS_SCAN):`
- Ce que font les lignes 47 et 147 : D3 considère une URL suspecte dès qu'elle contient l'un des motifs, dont la sous-chaîne générique `admin`, ce qui fait aussi correspondre les URL légitimes du test.
- Ce que le README attend : D3 signale les URL typiques d'un scanner, et les pages légitimes du site ne doivent jamais apparaître.
