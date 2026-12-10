"""Exercice 4 Q4 : petit client en ligne de commande pour les articles.

Utilisation :
    python blog.py lire 5
    python blog.py creer "Titre" "Contenu"
    python blog.py modifier 5 "Nouveau titre"
    python blog.py supprimer 5
"""
import argparse
import json
import sys

import requests

BASE_URL = "https://jsonplaceholder.typicode.com"
TIMEOUT = 5
HEADERS = {"Content-Type": "application/json; charset=UTF-8"}


def afficher(reponse):
    print(f"HTTP {reponse.status_code}")
    print(json.dumps(reponse.json(), indent=2, ensure_ascii=False))


def lire(args):
    return requests.get(f"{BASE_URL}/posts/{args.id}", timeout=TIMEOUT)


def creer(args):
    data = {"title": args.titre, "body": args.contenu, "userId": args.user}
    return requests.post(f"{BASE_URL}/posts", json=data, headers=HEADERS,
                         timeout=TIMEOUT)


def modifier(args):
    # PATCH : on ne change que le titre, le reste de l'article est conservé
    return requests.patch(f"{BASE_URL}/posts/{args.id}",
                          json={"title": args.titre}, headers=HEADERS,
                          timeout=TIMEOUT)


def supprimer(args):
    return requests.delete(f"{BASE_URL}/posts/{args.id}", timeout=TIMEOUT)


def main():
    parser = argparse.ArgumentParser(description="Client CLI JSONPlaceholder")
    sub = parser.add_subparsers(dest="commande", required=True)

    p = sub.add_parser("lire", help="afficher un article")
    p.add_argument("id", type=int)
    p.set_defaults(action=lire)

    p = sub.add_parser("creer", help="créer un article")
    p.add_argument("titre")
    p.add_argument("contenu")
    p.add_argument("--user", type=int, default=1, help="userId (défaut : 1)")
    p.set_defaults(action=creer)

    p = sub.add_parser("modifier", help="modifier le titre d'un article")
    p.add_argument("id", type=int)
    p.add_argument("titre")
    p.set_defaults(action=modifier)

    p = sub.add_parser("supprimer", help="supprimer un article")
    p.add_argument("id", type=int)
    p.set_defaults(action=supprimer)

    args = parser.parse_args()
    try:
        reponse = args.action(args)
        reponse.raise_for_status()
    except requests.exceptions.HTTPError:
        print(f"Erreur HTTP {reponse.status_code} : article introuvable ?")
        sys.exit(1)
    except requests.exceptions.RequestException as e:
        print(f"Erreur réseau : {e}")
        sys.exit(1)
    afficher(reponse)


if __name__ == "__main__":
    main()
