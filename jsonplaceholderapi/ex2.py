import time
from collections import defaultdict

import requests

BASE_URL = "https://jsonplaceholder.typicode.com"
TIMEOUT = 5

# --- Q1 : URL réellement appelée ---
reponse = requests.get(f"{BASE_URL}/todos", params={"userId": 3, "completed": "true"})

print(reponse.url)

# --- Q2 : tâches de l'utilisateur 5 ---
user5_todos = requests.get(f"{BASE_URL}/todos", params={"userId": 5}).json()
finished = sum(1 for t in user5_todos if t["completed"])
print(f"\nFinished   : {finished}\nUnfinished : {len(user5_todos) - finished}")


# Liste des utilisateurs
users = requests.get(f"{BASE_URL}/users", timeout=TIMEOUT).json()

# --- Q3a : une requête filtrée par utilisateur (10 appels) ---
debut = time.perf_counter()
taux_a = {}
for u in users:
    todos = requests.get(f"{BASE_URL}/todos", params={"userId": u["id"]},
                            timeout=TIMEOUT).json()
    taux_a[u["id"]] = 100 * sum(t["completed"] for t in todos) / len(todos)
duree_a = time.perf_counter() - debut

# --- Q3b : une seule requête, regroupement en Python ---
debut = time.perf_counter()
todos = requests.get(f"{BASE_URL}/todos", timeout=TIMEOUT).json()
groupes = defaultdict(list)
for t in todos:
    groupes[t["userId"]].append(t["completed"])
taux_b = {uid: 100 * sum(v) / len(v) for uid, v in groupes.items()}
duree_b = time.perf_counter() - debut

print("\nTaux de tâches terminées par utilisateur :")
for u in users:
    print(f"  [{u['id']:>2}] {u['name']:<25} a) {taux_a[u['id']]:5.1f} %"
            f"   b) {taux_b[u['id']]:5.1f} %")

# --- Q4 : comparaison des temps ---
print(f"\nMéthode a (10 requêtes) : {duree_a:.3f} s")
print(f"Méthode b (1 requête)   : {duree_b:.3f} s")
# Explication :
# Chaque requête HTTP paie une latence réseau fixe (DNS, TLS, aller-retour),
# bien plus coûteuse que le traitement des données en Python.
# La méthode a paie cette latence 10 fois, la méthode b une seule fois :
# elle est donc nettement plus rapide malgré un volume téléchargé plus gros.

# --- Q5 : pagination, articles 11 à 20 ---
print("\nArticles 11 à 20 (page 2, 10 par page) :")
posts = requests.get(f"{BASE_URL}/posts", params={"_limit": 10, "_page": 2},
                        timeout=TIMEOUT).json()
for p in posts:
    print(f"  [{p['id']}] {p['title']}")