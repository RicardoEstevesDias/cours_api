import requests

BASE_URL = "https://jsonplaceholder.typicode.com"
TIMEOUT = 5
# Q5 : en-tête explicite
HEADERS = {"Content-Type": "application/json; charset=UTF-8"}


def main():
    # --- Q1 : POST ---
    nouvel_article = {"title": "Mon titre", "body": "Mon contenu", "userId": 1}
    r = requests.post(f"{BASE_URL}/posts", json=nouvel_article,
                      headers=HEADERS, timeout=TIMEOUT)
    print("--- POST ---")
    print("Code :", r.status_code, "| id attribué :", r.json()["id"])  # 201, id 101
    # 201 Created et non 200 OK : le code indique qu'une NOUVELLE ressource a été
    # créée (son id est renvoyé), alors que 200 signale juste une requête réussie.

    # --- Q2 : PUT (remplacement complet) vs PATCH (modification partielle) ---
    r_put = requests.put(f"{BASE_URL}/posts/1", json={"title": "Titre PUT"},
                         headers=HEADERS, timeout=TIMEOUT)
    r_patch = requests.patch(f"{BASE_URL}/posts/1", json={"title": "Titre PATCH"},
                             headers=HEADERS, timeout=TIMEOUT)
    print("\n--- PUT (titre seul) ---")
    print(r_put.status_code, r_put.json())
    print("--- PATCH (titre seul) ---")
    print(r_patch.status_code, r_patch.json())
    disparus = set(r_patch.json()) - set(r_put.json())
    print("Champs disparus avec PUT :", sorted(disparus))
    # PUT remplace la ressource entière : n'envoyer que le titre fait disparaître
    # "body" et "userId" (seuls restent title et id). PATCH ne modifie que le
    # titre et conserve tous les autres champs.

    # --- Q3 : DELETE ---
    r_del = requests.delete(f"{BASE_URL}/posts/1", timeout=TIMEOUT)
    print("\n--- DELETE ---")
    print("Code :", r_del.status_code, "| corps :", r_del.json())   # 200, {}

    # --- Q5 : vérification de l'en-tête réellement envoyé ---
    print("\n--- En-têtes envoyés avec le POST ---")
    print("Content-Type :", r.request.headers["Content-Type"])
    assert r.request.headers["Content-Type"] == HEADERS["Content-Type"]


if __name__ == "__main__":
    main()
