"""Exercice 6 : point d'entrée qui lance rapport.py (même options).

Le code est dans api.py (appels HTTP) et rapport.py (calculs et exports).
    python ex6.py [--user 3] [--format csv|json]
"""
import rapport

if __name__ == "__main__":
    rapport.main()
