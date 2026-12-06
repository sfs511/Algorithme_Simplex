
import numpy as np


def simplex(c, A, b, max_iterations=100, tolerance=1e-9, relations=None):
    """
    Résout un problème de maximisation :

        Max Z = c.X
        Sous contraintes : A.X (<=, >=, =) b
        X >= 0

    Méthode : simplexe en deux phases.
    """

    c = np.asarray(c, dtype=float)
    A = np.asarray(A, dtype=float)
    b = np.asarray(b, dtype=float)

    if A.ndim != 2:
        raise ValueError("A doit être une matrice à deux dimensions.")

    m, n = A.shape

    if c.ndim != 1 or b.ndim != 1:
        raise ValueError("c et b doivent être des vecteurs.")

    if len(c) != n or len(b) != m:
        raise ValueError("Dimensions incompatibles entre A, b et c.")

    if not all(np.all(np.isfinite(v)) for v in (A, b, c)):
        raise ValueError("Les coefficients doivent être finis.")

    if max_iterations <= 0:
        raise ValueError("max_iterations doit être positif.")

    if tolerance <= 0:
        raise ValueError("La tolérance doit être positive.")

    if relations is None:
        relations = ["<="] * m

    if len(relations) != m:
        raise ValueError("Il faut une relation par contrainte.")

    equivalences = {
        "<=": "<=", "≤": "<=",
        ">=": ">=", "≥": ">=",
        "=": "=", "==": "="
    }

    relations = [equivalences.get(str(r).strip()) for r in relations]

    if any(r is None for r in relations):
        raise ValueError("Relations acceptées : <=, >= ou =.")

    if m == 0:
        if np.any(c > tolerance):
            return {
                "status": "unbounded",
                "message": "Le problème est non borné.",
                "historique": []
            }

        return {
            "status": "optimal",
            "message": "Solution optimale trouvée.",
            "solution": np.zeros(n),
            "variables_ecart": np.array([]),
            "objectif": 0.0,
            "tableau_final": np.array([np.concatenate([-c, [0.0]])]),
            "base_finale": [],
            "historique": []
        }

    # Normalisation des seconds membres négatifs
    A = A.copy()
    b = b.copy()
    relations = relations.copy()

    for i in range(m):
        if b[i] < 0:
            A[i] *= -1
            b[i] *= -1
            if relations[i] == "<=":
                relations[i] = ">="
            elif relations[i] == ">=":
                relations[i] = "<="

    # Construction des variables auxiliaires
    colonnes = [A[:, j].copy() for j in range(n)]
    noms = [f"X{j + 1}" for j in range(n)]
    base = []
    artificielles = []
    auxiliaires = []

    for i, relation in enumerate(relations):
        colonne = np.zeros(m)

        if relation == "<=":
            colonne[i] = 1
            auxiliaires.append(len(colonnes))
            colonnes.append(colonne)
            noms.append(f"E{i + 1}")
            base.append(len(colonnes) - 1)

        elif relation == ">=":
            colonne[i] = -1
            auxiliaires.append(len(colonnes))
            colonnes.append(colonne)
            noms.append(f"S{i + 1}")

            artificielle = np.zeros(m)
            artificielle[i] = 1
            artificielles.append(len(colonnes))
            colonnes.append(artificielle)
            noms.append(f"A{i + 1}")
            base.append(len(colonnes) - 1)

        else:
            artificielle = np.zeros(m)
            artificielle[i] = 1
            artificielles.append(len(colonnes))
            colonnes.append(artificielle)
            noms.append(f"A{i + 1}")
            base.append(len(colonnes) - 1)

    matrice = np.column_stack(colonnes)
    tableau = np.zeros((m + 1, matrice.shape[1] + 1))
    tableau[:m, :-1] = matrice
    tableau[:m, -1] = b

    historique = []

    def enregistrer(numero, phase, entrant=None, sortant=None, pivot=None):
        historique.append({
            "iteration": numero,
            "phase": phase,
            "tableau": tableau.copy(),
            "base": base.copy(),
            "variable_entrante": entrant,
            "variable_sortante": sortant,
            "pivot": pivot,
            "noms_variables": noms.copy()
        })

    def pivoter(ligne, colonne):
        element = tableau[ligne, colonne]

        if abs(element) <= tolerance:
            raise ArithmeticError("Pivot numériquement nul.")

        tableau[ligne, :] /= element

        for i in range(m + 1):
            if i != ligne:
                facteur = tableau[i, colonne]
                tableau[i, :] -= facteur * tableau[ligne, :]

        ancienne_base = base[ligne]
        base[ligne] = colonne

        return ancienne_base, float(element)

    def optimiser(phase, numero_depart=0):
        enregistrer(numero_depart, phase)

        for iteration in range(1, max_iterations + 1):
            ligne_objectif = tableau[-1, :-1]

            candidats = np.where(ligne_objectif < -tolerance)[0]

            if len(candidats) == 0:
                return "optimal"

            colonne_pivot = int(candidats[0])
            coefficients = tableau[:m, colonne_pivot]

            admissibles = coefficients > tolerance

            if not np.any(admissibles):
                return "unbounded"

            rapports = np.full(m, np.inf)
            rapports[admissibles] = (
                tableau[:m, -1][admissibles]
                / coefficients[admissibles]
            )

            ligne_pivot = int(np.argmin(rapports))

            variable_sortante, element_pivot = pivoter(
                ligne_pivot, colonne_pivot
            )

            enregistrer(
                numero_depart + iteration,
                phase,
                entrant=colonne_pivot,
                sortant=variable_sortante,
                pivot=element_pivot
            )

        return "iteration_limit"

    # --------------------------------------------------
    # PHASE 1 : minimiser la somme des variables artificielles
    # --------------------------------------------------

    if artificielles:
        cout_phase1 = np.zeros(len(noms))

        for j in artificielles:
            cout_phase1[j] = -1

        tableau[-1, :-1] = -cout_phase1
        tableau[-1, -1] = 0

        # Mise en forme canonique de l'objectif
        for i, variable in enumerate(base):
            facteur = tableau[-1, variable]
            tableau[-1, :] -= facteur * tableau[i, :]

        statut = optimiser("Phase 1")

        if statut == "unbounded":
            return {
                "status": "error",
                "message": "Erreur pendant la phase 1.",
                "historique": historique
            }

        if statut == "iteration_limit":
            return {
                "status": "iteration_limit",
                "message": "Limite d'itérations atteinte en phase 1.",
                "historique": historique
            }

        if tableau[-1, -1] < -tolerance:
            return {
                "status": "infeasible",
                "message": "Le problème ne possède aucune solution admissible.",
                "historique": historique
            }

        # Sortir les variables artificielles de la base
        lignes_a_supprimer = []

        for i in range(m):
            if base[i] in artificielles:
                candidats = [
                    j for j in range(len(noms))
                    if j not in artificielles
                    and abs(tableau[i, j]) > tolerance
                ]

                if candidats:
                    pivoter(i, candidats[0])
                else:
                    lignes_a_supprimer.append(i)

        # Supprimer les contraintes redondantes
        for i in reversed(lignes_a_supprimer):
            tableau = np.delete(tableau, i, axis=0)
            del base[i]
            m -= 1

        # Supprimer les colonnes artificielles
        anciennes_colonnes = [
            j for j in range(len(noms))
            if j not in artificielles
        ]

        correspondance = {
            ancien: nouveau
            for nouveau, ancien in enumerate(anciennes_colonnes)
        }

        tableau = tableau[:, anciennes_colonnes + [tableau.shape[1] - 1]]
        base = [correspondance[v] for v in base]
        noms = [noms[j] for j in anciennes_colonnes]

    # --------------------------------------------------
    # PHASE 2 : optimiser la fonction objectif originale
    # --------------------------------------------------

    tableau[-1, :] = 0
    tableau[-1, :n] = -c

    for i, variable in enumerate(base):
        facteur = tableau[-1, variable]
        tableau[-1, :] -= facteur * tableau[i, :]

    statut = optimiser("Phase 2", len(historique))

    if statut == "unbounded":
        return {
            "status": "unbounded",
            "message": "Le problème est non borné.",
            "historique": historique
        }

    if statut == "iteration_limit":
        return {
            "status": "iteration_limit",
            "message": "Nombre maximal d'itérations atteint.",
            "historique": historique,
            "tableau_final": tableau.copy()
        }

    # Reconstruction de la solution
    solution_complete = np.zeros(len(noms))

    for i, variable in enumerate(base):
        solution_complete[variable] = tableau[i, -1]

    solution = solution_complete[:n]
    variables_ecart = solution_complete[n:]

    return {
        "status": "optimal",
        "message": "Solution optimale trouvée.",
        "solution": solution,
        "variables_ecart": variables_ecart,
        "objectif": float(np.dot(c, solution)),
        "tableau_final": tableau.copy(),
        "base_finale": base.copy(),
        "historique": historique,
        "noms_variables": noms,
        "relations": relations
    }
