from pathlib import Path
from numbers import Integral

import pandas as pd

SOURCE = Path(__file__).with_name("retail_assistant_magasin.csv")
COMMERCIAL = ("Hausse des ventes", "Promotion à vérifier")
ORDER = {"Critique": 0, "Élevée": 1, "Moyenne": 2}


def load():
    data = pd.read_csv(SOURCE, parse_dates=["date_maj_stock"])
    if data.isna().any().any() or data.duplicated(["magasin", "id_produit"]).any():
        raise ValueError("Données manquantes ou référence en double dans le magasin.")
    return data


def coverage(stock, sales):
    return 7 * stock / sales if sales else None


def variation(current, previous):
    return 100 * (current - previous) / previous if previous else None


def status(stock, threshold):
    if stock == 0:
        return "Rupture"
    return "Stock faible" if stock < threshold else "Aucune alerte de stock"


def snapshot(row, quantity=0):
    if not isinstance(quantity, Integral) or quantity < 0:
        raise ValueError("La réception doit être un entier positif ou nul.")
    stock = int(row.stock_actuel_unites) + quantity
    threshold = int(row.seuil_alerte_unites)
    return stock, stock - threshold, coverage(stock, row.ventes_7j_unites), status(stock, threshold)


def priorities(frame):
    alerts = frame[frame.alerte != "Aucune alerte"].copy()
    alerts["niveau"] = alerts.priorite.map(ORDER)
    alerts["jours"] = [coverage(r.stock_actuel_unites, r.ventes_7j_unites)
                       for r in alerts.itertuples()]
    return alerts.sort_values(["niveau", "jours", "id_produit"])
