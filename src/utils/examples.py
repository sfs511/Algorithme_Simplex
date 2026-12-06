
EXEMPLES = {

    # --------------------------------------------------
    # EXEMPLE 1 : CONTRAINTES <=
    # --------------------------------------------------

    "Problème simple de production": {
        "description": (
            "Un fabricant produit deux articles et cherche "
            "à maximiser son bénéfice."
        ),
        "objectif": "Maximiser Z = 3X1 + 2X2",
        "c": [3, 2],
        "A": [
            [1, 1],
            [1, 0],
            [0, 1]
        ],
        "b": [4, 2, 3],
        "relations": ["<=", "<=", "<="],
        "variables": ["Nougat mou (X1)", "Nougat dur (X2)"],
        "contraintes": [
            "X1 + X2 ≤ 4",
            "X1 ≤ 2",
            "X2 ≤ 3"
        ],
        "unites": ["unités", "unités", "unités"]
    },

    # --------------------------------------------------
    # EXEMPLE 2 : PROBLÈME DES NOUGATS
    # --------------------------------------------------

    "Problème des nougats": {
        "description": (
            "Une entreprise utilise deux machines pour produire "
            "des nougats mous et durs. Elle cherche à maximiser "
            "ses recettes."
        ),
        "objectif": "Maximiser Z = 30250X1 + 49600X2",
        "c": [30250, 49600],
        "A": [
            [300, 600],
            [900, 1200],
            [300, 300]
        ],
        "b": [4800000, 10800000, 3300000],
        "relations": ["<=", "<=", "<="],
        "variables": ["Machine 1", "Machine 2"],
        "contraintes": [
            "300X1 + 600X2 ≤ 4 800 000 (miel, en grammes)",
            "900X1 + 1200X2 ≤ 10 800 000 (sucre, en grammes)",
            "300X1 + 300X2 ≤ 3 300 000 (arachides, en grammes)"
        ],
        "unites": ["grammes", "grammes", "grammes"]
    },

    # --------------------------------------------------
    # EXEMPLE 3 : PRODUCTION INDUSTRIELLE
    # --------------------------------------------------

    "Problème de production industrielle": {
        "description": (
            "Une usine fabrique deux produits en utilisant "
            "des ressources limitées."
        ),
        "objectif": "Maximiser Z = 5X1 + 4X2",
        "c": [5, 4],
        "A": [
            [6, 4],
            [1, 2],
            [0, 1]
        ],
        "b": [24, 6, 2],
        "relations": ["<=", "<=", "<="],
        "variables": ["Produit A", "Produit B"],
        "contraintes": [
            "6X1 + 4X2 ≤ 24",
            "X1 + 2X2 ≤ 6",
            "X2 ≤ 2"
        ],
        "unites": ["unités", "unités", "unités"]
    },

    # --------------------------------------------------
    # EXEMPLE 4 : CONTRAINTE >=
    # --------------------------------------------------

    "Problème avec contrainte supérieure ou égale": {
        "description": (
            "Une entreprise doit respecter une production minimale "
            "tout en maximisant son bénéfice."
        ),
        "objectif": "Maximiser Z = 3X1 + 2X2",
        "c": [3, 2],
        "A": [
            [1, 1],
            [1, 0],
            [0, 1]
        ],
        "b": [4, 3, 2],
        "relations": [">=", "<=", "<="],
        "variables": ["Produit X1", "Produit X2"],
        "contraintes": [
            "X1 + X2 ≥ 4",
            "X1 ≤ 3",
            "X2 ≤ 2"
        ],
        "unites": ["unités", "unités", "unités"]
    },

    # --------------------------------------------------
    # EXEMPLE 5 : CONTRAINTE =
    # --------------------------------------------------

    "Problème avec contrainte d'égalité": {
        "description": (
            "Une entreprise doit répartir exactement quatre unités "
            "de production entre deux produits."
        ),
        "objectif": "Maximiser Z = 3X1 + 2X2",
        "c": [3, 2],
        "A": [
            [1, 1],
            [1, 0],
            [0, 1]
        ],
        "b": [4, 3, 3],
        "relations": ["=", "<=", "<="],
        "variables": ["Produit X1", "Produit X2"],
        "contraintes": [
            "X1 + X2 = 4",
            "X1 ≤ 3",
            "X2 ≤ 3"
        ],
        "unites": ["unités", "unités", "unités"]
    }
}
