"""Exercice 6 : rapport d'activité des utilisateurs JSONPlaceholder.

Utilisation :
    python rapport.py                     # rapport complet, CSV + JSON
    python rapport.py --user 3            # un seul utilisateur
    python rapport.py --format csv        # seulement rapport.csv
    python rapport.py --format json       # seulement rapport.json

Contraintes respectées :
- 5 requêtes HTTP au total (une par route : users, posts, comments, todos, albums)
- aucun identifiant ni nombre d'utilisateurs en dur : tout vient de /users
- arrêt propre avec message si l'API est injoignable
"""
import argparse
import csv
import json
import sys
from collections import Counter, defaultdict

import api

CHAMPS = ["id", "nom", "ville", "articles", "commentaires_recus",
          "taches", "taux_termine", "albums"]


def charger_donnees():
    """Une requête par route, renvoie un dict {route: liste}."""
    return {
        "users": api.get_users(),
        "posts": api.get_posts(),
        "comments": api.get_comments(),
        "todos": api.get_todos(),
        "albums": api.get_albums(),
    }


def construire_rapport(d):
    """Calcule les indicateurs par utilisateur, triés par commentaires reçus."""
    auteur_du_post = {p["id"]: p["userId"] for p in d["posts"]}

    articles = Counter(p["userId"] for p in d["posts"])
    commentaires = Counter(auteur_du_post[c["postId"]] for c in d["comments"]
                           if c["postId"] in auteur_du_post)
    albums = Counter(a["userId"] for a in d["albums"])
    taches = defaultdict(list)
    for t in d["todos"]:
        taches[t["userId"]].append(t["completed"])

    lignes = []
    for u in d["users"]:
        uid = u["id"]
        t = taches[uid]
        lignes.append({
            "id": uid,
            "nom": u["name"],
            "ville": u["address"]["city"],
            "articles": articles[uid],
            "commentaires_recus": commentaires[uid],
            "taches": len(t),
            "taux_termine": round(100 * sum(t) / len(t), 1) if t else 0.0,
            "albums": albums[uid],
        })
    # Tri décroissant sur les commentaires reçus (id croissant en cas d'égalité)
    lignes.sort(key=lambda l: (-l["commentaires_recus"], l["id"]))
    return lignes


def exporter_csv(lignes, chemin="rapport.csv"):
    with open(chemin, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CHAMPS)
        writer.writeheader()
        writer.writerows(lignes)
    print(f"-> {chemin} écrit ({len(lignes)} ligne(s))")


def exporter_json(lignes, chemin="rapport.json"):
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(lignes, f, indent=2, ensure_ascii=False)
    print(f"-> {chemin} écrit ({len(lignes)} entrée(s))")


def afficher_resume(lignes):
    # "Le plus actif" = total articles + commentaires reçus + tâches + albums
    def activite(l):
        return l["articles"] + l["commentaires_recus"] + l["taches"] + l["albums"]

    plus_actif = max(lignes, key=activite)
    moyenne = sum(l["taux_termine"] for l in lignes) / len(lignes)
    print("\n===== Résumé =====")
    print(f"Utilisateur le plus actif     : {plus_actif['nom']} "
          f"({activite(plus_actif)} éléments au total)")
    print(f"Taux moyen de tâches terminées : {moyenne:.1f} %")
    print(f"Requêtes HTTP envoyées         : {api.nb_requetes}")


def main():
    parser = argparse.ArgumentParser(description="Rapport d'activité JSONPlaceholder")
    parser.add_argument("--user", type=int, help="id d'un seul utilisateur")
    parser.add_argument("--format", choices=["csv", "json"],
                        help="un seul format d'export (défaut : les deux)")
    args = parser.parse_args()

    try:
        donnees = charger_donnees()
    except api.ApiError as e:
        print(f"Impossible de joindre l'API, rapport annulé.\nDétail : {e}")
        sys.exit(1)

    lignes = construire_rapport(donnees)
    if args.user is not None:
        lignes = [l for l in lignes if l["id"] == args.user]
        if not lignes:
            print(f"Aucun utilisateur avec l'id {args.user}.")
            sys.exit(1)

    if args.format in (None, "csv"):
        exporter_csv(lignes)
    if args.format in (None, "json"):
        exporter_json(lignes)
    afficher_resume(lignes)


if __name__ == "__main__":
    main()
