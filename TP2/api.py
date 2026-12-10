import time

import requests

BASE_URL = "https://jsonplaceholder.typicode.com"
TIMEOUT = 2
TENTATIVES = 3

# Nombre de requêtes HTTP réellement envoyées (essais compris)
nb_requetes = 0


class ApiError(Exception):
    """Erreur définitive lors d'un appel à l'API."""


def appel_api(chemin, params=None, tentatives=TENTATIVES):
    global nb_requetes
    url = f"{BASE_URL}{chemin}"
    for essai in range(1, tentatives + 1):
        try:
            nb_requetes += 1
            reponse = requests.get(url, params=params, timeout=TIMEOUT)
            if 400 <= reponse.status_code < 500:
                raise ApiError(f"{url} : erreur client HTTP {reponse.status_code}")
            reponse.raise_for_status()          # 5xx -> HTTPError -> nouvel essai
            return reponse.json()
        except (requests.exceptions.ConnectionError,
                requests.exceptions.Timeout,
                requests.exceptions.HTTPError) as e:
            erreur = e
        if essai < tentatives:
            time.sleep(2 ** (essai - 1))
    raise ApiError(f"{url} : échec après {tentatives} essais "
                   f"({type(erreur).__name__})")


# Une fonction par route : chacune n'envoie qu'une requête (hors nouveaux essais)
def get_users():
    return appel_api("/users")


def get_posts():
    return appel_api("/posts")


def get_comments():
    return appel_api("/comments")


def get_todos():
    return appel_api("/todos")


def get_albums():
    return appel_api("/albums")
