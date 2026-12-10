"""Exercice 5 : gérer les erreurs (404, panne réseau, lenteur, 5xx).

Tableau récapitulatif
+------------------------+-------------------------------------------+---------------------------------------------+
| Situation              | Exception ou code                         | Réaction du script                          |
+------------------------+-------------------------------------------+---------------------------------------------+
| Ressource introuvable  | 404 -> requests.exceptions.HTTPError      | Message clair, renvoie None, PAS de nouvel  |
|                        | (levée par raise_for_status())            | essai (réessayer ne changerait rien)        |
| Serveur injoignable    | requests.exceptions.ConnectionError       | Nouvel essai avec attente 1 s, 2 s, 4 s,    |
|                        |                                           | puis abandon avec message                   |
| Réponse trop lente     | requests.exceptions.Timeout               | Nouvel essai avec attente croissante,       |
|                        | (timeout=2)                               | puis abandon avec message                   |
| Erreur serveur         | 5xx (500, 502, 503...) -> HTTPError       | Nouvel essai avec attente croissante        |
|                        |                                           | (erreur souvent temporaire), puis abandon   |
+------------------------+-------------------------------------------+---------------------------------------------+
"""
import time

import requests

BASE_URL = "https://jsonplaceholder.typicode.com"
TIMEOUT = 2   # Q4 : délai maximal appliqué à toutes les requêtes


def get_user(user_id):
    """Q2 : renvoie le dict de l'utilisateur, ou None s'il n'existe pas."""
    try:
        reponse = requests.get(f"{BASE_URL}/users/{user_id}", timeout=TIMEOUT)
        reponse.raise_for_status()
        return reponse.json()
    except requests.exceptions.HTTPError:
        if reponse.status_code == 404:
            print(f"L'utilisateur {user_id} n'existe pas (HTTP 404).")
        else:
            print(f"Erreur HTTP {reponse.status_code} pour l'utilisateur {user_id}.")
    except requests.exceptions.Timeout:
        print(f"Délai de {TIMEOUT} s dépassé.")
    except requests.exceptions.ConnectionError:
        print("Serveur injoignable.")
    return None


def appel_api(url, tentatives=3, **kwargs):
    """Q5 : GET avec nouveaux essais sur erreur réseau ou 5xx.

    Attente croissante entre les essais : 1 s, 2 s, 4 s...
    Pas de nouvel essai sur une erreur 4xx (404 notamment) : c'est une erreur
    du client, la refaire donnerait le même résultat.
    Renvoie la réponse, ou None en cas d'échec définitif.
    """
    kwargs.setdefault("timeout", TIMEOUT)
    for essai in range(1, tentatives + 1):
        try:
            reponse = requests.get(url, **kwargs)
            if reponse.status_code >= 500:
                raise requests.exceptions.HTTPError(
                    f"Erreur serveur {reponse.status_code}", response=reponse)
            reponse.raise_for_status()          # 4xx -> HTTPError non réessayée
            return reponse
        except requests.exceptions.HTTPError as e:
            if e.response is not None and e.response.status_code < 500:
                print(f"Erreur client {e.response.status_code} : pas de nouvel essai.")
                return None
            erreur = e
        except (requests.exceptions.ConnectionError,
                requests.exceptions.Timeout) as e:
            erreur = e
        if essai < tentatives:
            attente = 2 ** (essai - 1)          # 1, 2, 4...
            print(f"  Essai {essai}/{tentatives} échoué "
                  f"({type(erreur).__name__}), nouvel essai dans {attente} s")
            time.sleep(attente)
    print(f"Échec après {tentatives} essais : {type(erreur).__name__}")
    return None


def main():
    # --- Q1 : ressource inexistante ---
    r = requests.get(f"{BASE_URL}/users/999", timeout=TIMEOUT)
    print("--- Q1 ---")
    print("Code :", r.status_code, "| reponse.json() :", r.json())
    # -> 404 et un objet JSON vide {} : pas d'exception levée par requests,
    #    il faut vérifier le code soi-même (ou appeler raise_for_status()).

    print("\n--- Q2 ---")
    print("get_user(1)   ->", get_user(1)["name"])
    print("get_user(999) ->", get_user(999))

    # --- Q3 : panne réseau simulée ---
    print("\n--- Q3 ---")
    try:
        requests.get("https://jsonplaceholder.invalid/users", timeout=TIMEOUT)
    except requests.exceptions.ConnectionError as e:
        print("ConnectionError interceptée :", type(e).__name__)

    # --- Q4 : timeout simulé (délai volontairement minuscule) ---
    print("\n--- Q4 ---")
    try:
        requests.get(f"{BASE_URL}/photos", timeout=0.001)
    except requests.exceptions.Timeout as e:
        print("Timeout intercepté :", type(e).__name__)

    # --- Q5 : appel_api avec nouveaux essais ---
    print("\n--- Q5 ---")
    print("Route valide :")
    r = appel_api(f"{BASE_URL}/users/1")
    print("  ->", r.status_code if r else None)
    print("404 (aucun nouvel essai attendu) :")
    appel_api(f"{BASE_URL}/users/999")
    print("Serveur injoignable (3 essais, attentes 1 s puis 2 s) :")
    appel_api("https://jsonplaceholder.invalid/users")


if __name__ == "__main__":
    main()
