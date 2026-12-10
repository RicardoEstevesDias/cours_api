from collections import Counter

import requests

BASE_URL = "https://jsonplaceholder.typicode.com"
TIMEOUT = 5

# --- Chargement unique des 3 routes (3 requêtes HTTP au total) ---
users = requests.get(f"{BASE_URL}/users", timeout=TIMEOUT).json()
posts = requests.get(f"{BASE_URL}/posts", timeout=TIMEOUT).json()
comments = requests.get(f"{BASE_URL}/comments", timeout=TIMEOUT).json()

# Index pour des recherches en O(1), comme des index en base de données
users_par_id = {u["id"]: u for u in users}
posts_par_id = {p["id"]: p for p in posts}
nb_comments_par_post = Counter(c["postId"] for c in comments)


def afficher_article(post_id):
    """Q1 : titre, auteur et nombre de commentaires d'un article."""
    post = posts_par_id[post_id]
    auteur = users_par_id[post["userId"]]
    titre = post["title"]
    if len(titre) > 45:
        titre = titre[:45] + "..."
    print(f"Titre    : {titre}")
    print(f"Auteur   : {auteur['name']}")
    print(f"Comment. : {nb_comments_par_post[post_id]}")


def main():
    print("--- Q1 ---")
    afficher_article(1)

    # --- Q2 : utilisateur dont les articles ont reçu le plus de commentaires ---
    total_par_user = Counter()
    for c in comments:
        auteur_id = posts_par_id[c["postId"]]["userId"]
        total_par_user[auteur_id] += 1
    top_id, top_total = total_par_user.most_common(1)[0]
    print("\n--- Q2 ---")
    print(f"{users_par_id[top_id]['name']} : {top_total} commentaires reçus")
    # Remarque : chaque article a 5 commentaires et chaque utilisateur 10 articles,
    # donc tous sont à égalité (50) ; most_common renvoie le premier rencontré.

    # --- Q3 : domaines e-mail des commentateurs des articles de l'utilisateur 1 ---
    posts_u1 = {p["id"] for p in posts if p["userId"] == 1}
    domaines = sorted({c["email"].split("@")[1].lower()
                       for c in comments if c["postId"] in posts_u1})
    print("\n--- Q3 ---")
    print(f"{len(domaines)} domaines distincts :")
    for d in domaines:
        print("  ", d)

    print("\nRequêtes HTTP envoyées : 3")


if __name__ == "__main__":
    main()
