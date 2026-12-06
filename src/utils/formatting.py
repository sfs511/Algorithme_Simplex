
import math


def format_nombre(valeur):
    """
    Formate un nombre sans afficher les zéros décimaux inutiles.

    Exemples :
        10.0000 -> "10"
        2.5000  -> "2.5"
        0.0     -> "0"
        None    -> "—"
    """

    if valeur is None:
        return "—"

    try:
        nombre = float(valeur)
    except (TypeError, ValueError, OverflowError):
        return str(valeur)

    if math.isnan(nombre):
        return "NaN"

    if math.isinf(nombre):
        return "∞" if nombre > 0 else "-∞"

    if abs(nombre) < 1e-12:
        nombre = 0.0

    return format(nombre, ".15g")
