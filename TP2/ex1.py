import requests

BASE_URL = "https://jsonplaceholder.typicode.com"


def get_user(user_id):
    """Renvoie le dictionnaire de l'utilisateur user_id."""
    reponse = requests.get(f"{BASE_URL}/users/{user_id}", timeout=5)
    return reponse.json()


# --- Q1 : code de départ + type renvoyé par .json() ---
reponse = requests.get(f"{BASE_URL}/users/1")
print(reponse.status_code)
print(reponse.json()) # Renvoie un 'dict'/dictionnaire (objet Python)

# --- Q2 : nom, e-mail et ville (la ville est imbriquée dans "address") ---
user1 = reponse.json()

print("\nUtilisateur 1")
print("="*30)
print(f"Nom   : {user1['name']:}\nEmail : {user1['email']}\nVille : {user1['address']['city']}")
print("="*30)

# --- Q3 : utilisation de la fonction get_user ---
user = get_user(2)
print(f"\nget_user(2) -> {user['name']} ({user['email']})")

# --- Q4 : liste complète, une ligne par utilisateur ---
users = requests.get(f"{BASE_URL}/users").json()

print("\nLISTE DES UTILISATEURS:")
print("="*30)
for u in users:
    print(f"[{u['id']}] {u['name']} - {u['company']['name']}")
