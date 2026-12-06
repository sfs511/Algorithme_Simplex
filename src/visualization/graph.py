
import numpy as np
import plotly.graph_objects as go
from itertools import combinations


# ==================================================
# 1. NORMALISATION DES RELATIONS
# ==================================================

def normaliser_relations(relations, nombre):
    """Normalise les signes des contraintes."""

    if relations is None:
        return ["<="] * nombre

    equivalences = {
        "≤": "<=",
        "<=": "<=",
        "≥": ">=",
        ">=": ">=",
        "=": "=",
        "==": "="
    }

    if len(relations) != nombre:
        raise ValueError("Il faut une relation par contrainte.")

    resultat = [
        equivalences.get(str(r).strip())
        for r in relations
    ]

    if any(r is None for r in resultat):
        raise ValueError("Relations acceptées : <=, >= ou =.")

    return resultat


# ==================================================
# 2. VÉRIFICATION D'UN POINT
# ==================================================

def point_realisable(point, A, b, relations, tolerance=1e-8):
    """Vérifie si un point satisfait toutes les contraintes."""

    point = np.asarray(point, dtype=float)

    if point.shape != (2,):
        return False

    if not np.all(np.isfinite(point)):
        return False

    # Non-négativité des variables
    if np.any(point < -tolerance):
        return False

    valeurs = A @ point

    for i, relation in enumerate(relations):

        marge = tolerance * max(
            1.0,
            abs(float(b[i])),
            abs(float(valeurs[i]))
        )

        if relation == "<=":
            if valeurs[i] > b[i] + marge:
                return False

        elif relation == ">=":
            if valeurs[i] < b[i] - marge:
                return False

        elif relation == "=":
            if abs(valeurs[i] - b[i]) > marge:
                return False

    return True


# ==================================================
# 3. RECHERCHE DES SOMMETS
# ==================================================

def trouver_sommets(A, b, relations=None, tolerance=1e-8):
    """
    Recherche les intersections réalisables des contraintes.

    Fonctionne pour deux variables positives ou nulles.
    """

    A = np.asarray(A, dtype=float)
    b = np.asarray(b, dtype=float)

    if A.ndim != 2 or A.shape[1] != 2:
        raise ValueError(
            "Le graphique exige exactement deux variables."
        )

    if b.ndim != 1 or len(b) != len(A):
        raise ValueError("Dimensions incompatibles entre A et b.")

    if not np.all(np.isfinite(A)) or not np.all(np.isfinite(b)):
        raise ValueError("Les coefficients doivent être finis.")

    relations = normaliser_relations(relations, len(A))

    # Vérification des contraintes sans coefficients
    for i in range(len(A)):

        if np.all(np.abs(A[i]) <= tolerance):

            if not point_realisable(
                [0.0, 0.0],
                A[i:i + 1],
                b[i:i + 1],
                [relations[i]],
                tolerance
            ):
                return []

    # Les axes sont également des frontières
    lignes = list(A) + [
        np.array([1.0, 0.0]),
        np.array([0.0, 1.0])
    ]

    seconds = list(b) + [0.0, 0.0]

    sommets = []

    for i, j in combinations(range(len(lignes)), 2):

        matrice = np.array(
            [lignes[i], lignes[j]],
            dtype=float
        )

        valeurs = np.array(
            [seconds[i], seconds[j]],
            dtype=float
        )

        if np.linalg.matrix_rank(matrice, tol=tolerance) < 2:
            continue

        try:
            point = np.linalg.solve(matrice, valeurs)
        except np.linalg.LinAlgError:
            continue

        if point_realisable(
            point, A, b, relations, tolerance
        ):

            point = np.maximum(point, 0.0)

            if not any(
                np.allclose(
                    point,
                    ancien,
                    atol=tolerance,
                    rtol=tolerance
                )
                for ancien in sommets
            ):
                sommets.append(point)

    # Ordonner les sommets autour de leur centre
    if len(sommets) >= 3:

        centre = np.mean(sommets, axis=0)

        sommets.sort(
            key=lambda p: np.arctan2(
                p[1] - centre[1],
                p[0] - centre[0]
            )
        )

    return sommets


# ==================================================
# 4. DÉTECTION D'UNE RÉGION BORNÉE
# ==================================================

def region_est_bornee(A, relations, tolerance=1e-8):
    """
    Détermine si la région réalisable est bornée.

    On recherche une direction non nulle d = (d1, d2)
    qui respecte les contraintes homogènes et d1,d2 >= 0.

    On pose d1 + d2 = 1, puis on vérifie s'il existe
    une direction réalisable.
    """

    # d1 = t et d2 = 1 - t, avec 0 <= t <= 1
    borne_min = 0.0
    borne_max = 1.0

    for ligne, relation in zip(A, relations):

        a1, a2 = ligne

        # a1*d1 + a2*d2 = a2 + (a1-a2)*t
        p = float(a2)
        q = float(a1 - a2)

        marge = tolerance * max(
            1.0,
            abs(float(a1)),
            abs(float(a2))
        )

        # Transformer >= en <=
        if relation == ">=":
            p = -p
            q = -q

        if relation == "=":

            # Une égalité impose les deux inégalités
            # p + q*t <= marge
            # -(p + q*t) <= marge
            contraintes = [
                (p, q),
                (-p, -q)
            ]

        else:
            contraintes = [(p, q)]

        for p_local, q_local in contraintes:

            if abs(q_local) <= tolerance:

                if p_local > marge:
                    return True

                continue

            limite = (marge - p_local) / q_local

            if q_local > 0:
                borne_max = min(borne_max, limite)
            else:
                borne_min = max(borne_min, limite)

            if borne_min > borne_max + tolerance:
                return True

    # Une direction non nulle existe si l'intervalle
    # contient encore une valeur possible.
    direction_possible = borne_min <= borne_max + tolerance

    return not direction_possible


# ==================================================
# 5. CALCUL DE L'AIRE DU POLYGONE
# ==================================================

def calculer_aire(sommets):
    """Calcule l'aire d'un polygone avec la formule de Shoelace."""

    if len(sommets) < 3:
        return 0.0

    points = np.asarray(sommets, dtype=float)

    x = points[:, 0]
    y = points[:, 1]

    aire = 0.5 * abs(
        np.dot(x, np.roll(y, 1))
        - np.dot(y, np.roll(x, 1))
    )

    return float(aire)


# ==================================================
# 6. CRÉATION DU GRAPHIQUE
# ==================================================

def creer_graphique(
    A,
    b,
    c=None,
    solution=None,
    relations=None
):
    """
    Construit le graphique du problème de programmation linéaire.

    Affiche :
    - Les droites de contraintes
    - La région réalisable si elle est bornée
    - Les sommets réalisables
    - La solution optimale
    - Une légende et les coordonnées des sommets
    """

    A = np.asarray(A, dtype=float)
    b = np.asarray(b, dtype=float)

    if A.ndim != 2 or A.shape[1] != 2:
        raise ValueError("Deux variables sont nécessaires.")

    if b.ndim != 1 or len(A) != len(b):
        raise ValueError("Dimensions incompatibles.")

    if not np.all(np.isfinite(A)) or not np.all(np.isfinite(b)):
        raise ValueError("Les coefficients doivent être finis.")

    if c is not None:

        c = np.asarray(c, dtype=float)

        if c.shape != (2,) or not np.all(np.isfinite(c)):
            raise ValueError(
                "La fonction objectif doit contenir deux coefficients finis."
            )

    relations = normaliser_relations(relations, len(A))

    sommets = trouver_sommets(A, b, relations)

    bornee = region_est_bornee(A, relations)

    aire = calculer_aire(sommets)

    # --------------------------------------------------
    # Limites du graphique
    # --------------------------------------------------

    max_x = max(
        [float(p[0]) for p in sommets] + [5.0]
    )

    max_y = max(
        [float(p[1]) for p in sommets] + [5.0]
    )

    max_x = max_x * 1.25 + 0.5
    max_y = max_y * 1.25 + 0.5

    x_values = np.linspace(0, max_x, 400)

    fig = go.Figure()

    # --------------------------------------------------
    # Région réalisable
    # --------------------------------------------------

    if bornee and len(sommets) >= 3 and aire > 1e-10:

        xs = [float(p[0]) for p in sommets]
        ys = [float(p[1]) for p in sommets]

        fig.add_trace(
            go.Scatter(
                x=xs,
                y=ys,
                mode="lines",
                fill="toself",
                fillcolor="rgba(0, 200, 120, 0.20)",
                line=dict(
                    color="rgba(0, 180, 100, 0.8)",
                    width=2
                ),
                name="Région réalisable",
                hoverinfo="skip"
            )
        )

    # --------------------------------------------------
    # Droites des contraintes
    # --------------------------------------------------

    for i, (ligne, second, relation) in enumerate(
        zip(A, b, relations)
    ):

        a1, a2 = ligne

        nom = f"C{i + 1} : {relation}"

        if abs(a1) <= 1e-12 and abs(a2) <= 1e-12:
            continue

        # Droite non verticale
        if abs(a2) > 1e-12:

            y_values = (second - a1 * x_values) / a2

            y_values = np.where(
                (y_values >= 0) & (y_values <= max_y),
                y_values,
                np.nan
            )

            fig.add_trace(
                go.Scatter(
                    x=x_values,
                    y=y_values,
                    mode="lines",
                    name=nom,
                    line=dict(width=2),
                    hovertemplate=(
                        f"{nom}<br>"
                        "X1=%{x:~g}<br>"
                        "X2=%{y:~g}"
                        "<extra></extra>"
                    )
                )
            )

        # Droite verticale
        elif abs(a1) > 1e-12:

            x = second / a1

            if 0 <= x <= max_x:

                fig.add_trace(
                    go.Scatter(
                        x=[x, x],
                        y=[0, max_y],
                        mode="lines",
                        name=nom,
                        line=dict(
                            width=2,
                            dash="dash"
                        ),
                        hovertemplate=(
                            f"{nom}<br>"
                            "X1=%{x:~g}<br>"
                            "X2=%{y:~g}"
                            "<extra></extra>"
                        )
                    )
                )

    # --------------------------------------------------
    # Sommets réalisables
    # --------------------------------------------------

    if sommets:

        xs = [float(p[0]) for p in sommets]
        ys = [float(p[1]) for p in sommets]

        etiquettes = [
            f"S{i + 1}"
            for i in range(len(sommets))
        ]

        fig.add_trace(
            go.Scatter(
                x=xs,
                y=ys,
                mode="markers+text",
                text=etiquettes,
                textposition="top center",
                marker=dict(
                    size=10,
                    color="#A855F7",
                    line=dict(
                        width=1,
                        color="white"
                    )
                ),
                name="Sommets réalisables",
                hovertemplate=(
                    "<b>%{text}</b><br>"
                    "X1=%{x:~g}<br>"
                    "X2=%{y:~g}"
                    "<extra></extra>"
                )
            )
        )

    # --------------------------------------------------
    # Solution optimale
    # --------------------------------------------------

    if solution is not None:

        solution = np.asarray(solution, dtype=float)

        if solution.shape != (2,):
            raise ValueError(
                "La solution graphique doit contenir deux variables."
            )

        if not np.all(np.isfinite(solution)):
            raise ValueError(
                "Les coordonnées de la solution doivent être finies."
            )

        if not point_realisable(
            solution, A, b, relations
        ):
            raise ValueError(
                "La solution optimale fournie ne respecte pas les contraintes."
            )

        fig.add_trace(
            go.Scatter(
                x=[float(solution[0])],
                y=[float(solution[1])],
                mode="markers+text",
                text=["Optimum"],
                textposition="top right",
                marker=dict(
                    size=17,
                    color="red",
                    symbol="star",
                    line=dict(
                        width=1,
                        color="white"
                    )
                ),
                name="Solution optimale",
                hovertemplate=(
                    "<b>Solution optimale</b><br>"
                    "X1=%{x:~g}<br>"
                    "X2=%{y:~g}"
                    "<extra></extra>"
                )
            )
        )

    # --------------------------------------------------
    # Mise en forme
    # --------------------------------------------------

    fig.update_layout(
        title={
            "text": "Visualisation du problème de programmation linéaire",
            "x": 0.5,
            "xanchor": "center"
        },
        xaxis_title="Variable X1",
        yaxis_title="Variable X2",
        template="plotly_white",
        height=700,
        hovermode="closest",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="center",
            x=0.5
        ),
        margin=dict(
            l=70,
            r=40,
            t=110,
            b=70
        )
    )

    fig.update_xaxes(
        range=[0, max_x],
        zeroline=True,
        showgrid=True
    )

    fig.update_yaxes(
        range=[0, max_y],
        zeroline=True,
        showgrid=True
    )

    return fig, sommets
