from pathlib import Path

from logwatch import lire_log


FICHIER_LOG = "dix-echecs.log"


if __name__ == "__main__":
    fichier_log = Path(__file__).with_name(FICHIER_LOG)
    entrees, lignes_ignorees = lire_log(fichier_log)
    print(f"Nombre de requetes lues : {len(entrees)}")
    print(f"Nombre de lignes ignorees : {lignes_ignorees}")

    requetes_par_famille = {"2xx": 0, "3xx": 0, "4xx": 0, "5xx": 0}
    for entree in entrees:
        famille = str(entree["statut"])[0] + "xx"
        if famille in requetes_par_famille:
            requetes_par_famille[famille] = requetes_par_famille.get(famille, 0) + 1

    total_par_famille = sum(requetes_par_famille.values())
    print(f"Requetes par famille : {requetes_par_famille}")
    print(f"Somme des requetes par famille : {total_par_famille}")
    if total_par_famille != len(entrees):
        raise ValueError("La somme des familles 2xx a 5xx ne correspond pas au nombre de requetes lues.")
    part_5xx = requetes_par_famille["5xx"] / len(entrees)
    print(f"Part des reponses 5xx : {part_5xx:.1%}")

    requetes_par_ip = {}
    for entree in entrees:
        ip = entree["ip"]
        requetes_par_ip[ip] = requetes_par_ip.get(ip, 0) + 1

    total_par_ip = sum(requetes_par_ip.values())
    print(f"Requetes par IP : {requetes_par_ip}")
    print(f"Somme des requetes par IP : {total_par_ip}")
    if total_par_ip != len(entrees):
        raise ValueError("La somme par IP ne correspond pas au nombre de requetes lues.")

    echecs_connexion_par_ip = {}
    for entree in entrees:
        if (
            entree["methode"] == "POST"
            and entree["url"] == "/login"
            and entree["statut"] in (401, 403)
        ):
            ip = entree["ip"]
            echecs_connexion_par_ip[ip] = echecs_connexion_par_ip.get(ip, 0) + 1

    requetes_par_minute = {}
    for entree in entrees:
        minute = entree["date"][:17]
        requetes_par_minute[minute] = requetes_par_minute.get(minute, 0) + 1

    minute_max = None
    for minute, nombre in requetes_par_minute.items():
        if minute_max is None or nombre > requetes_par_minute[minute_max]:
            minute_max = minute

    total_par_minute = sum(requetes_par_minute.values())
    if total_par_minute != len(entrees):
        raise ValueError("La somme par minute ne correspond pas au nombre de requetes lues.")
    charge_calculee = round(total_par_minute / len(requetes_par_minute), 1)
    print(f"Charge moyenne par minute : {charge_calculee}")
    print(f"Minute la plus chargee : {minute_max} ({requetes_par_minute[minute_max]} requetes)")

    fenetre_minutes = 5
    requetes_par_fenetre = {}
    for minute, nombre in requetes_par_minute.items():
        numero_minute = int(minute[-2:])
        debut = numero_minute - numero_minute % fenetre_minutes
        fenetre = f"{minute[:-2]}{debut:02d}"
        requetes_par_fenetre[fenetre] = requetes_par_fenetre.get(fenetre, 0) + nombre

    fenetre_max = None
    for fenetre, nombre in requetes_par_fenetre.items():
        if fenetre_max is None or nombre > requetes_par_fenetre[fenetre_max]:
            fenetre_max = fenetre

    total_par_fenetre = sum(requetes_par_fenetre.values())
    if total_par_fenetre != len(entrees):
        raise ValueError("La somme par fenetre de cinq minutes ne correspond pas au nombre de requetes lues.")
    print(f"Fenetre de cinq minutes la plus chargee : {fenetre_max} ({requetes_par_fenetre[fenetre_max]} requetes)")
