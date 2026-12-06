
import numpy as np


def valider_probleme(c, A, b, relations=None):
    """
    Vérifie les données d'un problème de programmation linéaire.

    Modèle accepté :
        Maximiser Z = c.X
        Sous contraintes : A.X (<=, >= ou =) b
        Avec X >= 0.

    Les seconds membres négatifs sont autorisés :
    ils sont normalisés par le solveur en deux phases.
    """

    erreurs = []

    # 1. Conversion des données en tableaux numériques
    try:
        c = np.asarray(c, dtype=float)
        A = np.asarray(A, dtype=float)
        b = np.asarray(b, dtype=float)
    except (ValueError, TypeError, OverflowError):
        return ["Toutes les valeurs doivent être numériques."]

    # 2. Vérification des dimensions
    if c.ndim != 1:
        return ["La fonction objectif doit être un tableau à une dimension."]

    if A.ndim != 2:
        return ["La matrice des contraintes doit être à deux dimensions."]

    if b.ndim != 1:
        return ["Les seconds membres doivent former un tableau à une dimension."]

    nb_variables = len(c)
    nb_contraintes = len(b)

    if nb_variables == 0:
        erreurs.append("Le problème doit contenir au moins une variable.")

    if nb_contraintes == 0:
        erreurs.append("Le problème doit contenir au moins une contrainte.")

    if A.shape[1] != nb_variables:
        erreurs.append(
            "Le nombre de colonnes de la matrice A doit correspondre "
            "au nombre de variables."
        )

    if A.shape[0] != nb_contraintes:
        erreurs.append(
            "Le nombre de lignes de la matrice A doit correspondre "
            "au nombre de contraintes."
        )

    if erreurs:
        return erreurs

    # 3. Vérification des valeurs numériques
    if not np.all(np.isfinite(c)):
        erreurs.append(
            "Les coefficients de la fonction objectif doivent être finis."
        )

    if not np.all(np.isfinite(A)):
        erreurs.append(
            "Les coefficients des contraintes doivent être finis."
        )

    if not np.all(np.isfinite(b)):
        erreurs.append("Les seconds membres doivent être finis.")

    if erreurs:
        return erreurs

    # 4. Vérification des relations
    relations_acceptees = {
        "<=": "<=",
        "≤": "<=",
        ">=": ">=",
        "≥": ">=",
        "=": "=",
        "==": "="
    }

    if relations is None:
        relations = ["<="] * nb_contraintes

    try:
        if len(relations) != nb_contraintes:
            erreurs.append(
                "Il faut exactement une relation par contrainte."
            )
            return erreurs
    except TypeError:
        return ["Les relations doivent être fournies sous forme de liste."]

    for i, relation in enumerate(relations):
        relation_normalisee = relations_acceptees.get(
            str(relation).strip()
        )

        if relation_normalisee is None:
            erreurs.append(
                f"Relation invalide pour la contrainte {i + 1} : "
                f"{relation}. Utilisez ≤, ≥ ou =."
            )

    return erreurs
