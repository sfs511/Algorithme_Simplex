
import sys
from pathlib import Path

import streamlit as st
import numpy as np
import pandas as pd
import plotly.express as px

# --------------------------------------------------
# 1. IMPORTS DU PROJET
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.utils.formatting import format_nombre


# --------------------------------------------------
# 2. CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Résultats",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Résultats et interprétation")

st.write(
    "Cette page présente la solution obtenue par le simplexe, "
    "analyse les contraintes et visualise l'utilisation des ressources."
)


# --------------------------------------------------
# 3. RÉCUPÉRATION DES DONNÉES
# --------------------------------------------------

A = st.session_state.get("probleme_A")
b = st.session_state.get("probleme_b")
c = st.session_state.get("probleme_c")
relations = st.session_state.get("probleme_relations")
resultat = st.session_state.get("resultat_simplexe")

if A is None or b is None or c is None:
    st.warning(
        "Aucun problème disponible. Rendez-vous dans Formulation "
        "pour saisir un problème."
    )
    st.stop()

if resultat is None:
    st.info(
        "Vous devez d'abord résoudre le problème dans Formulation."
    )
    st.stop()


# --------------------------------------------------
# 4. VÉRIFICATION DU STATUT
# --------------------------------------------------

statut = resultat.get("status", "inconnu")

if statut != "optimal":

    st.error("Aucune solution optimale n'a été trouvée.")

    if statut == "infeasible":
        st.warning(
            "Le problème est irréalisable : les contraintes "
            "ne possèdent aucune solution commune."
        )

    elif statut == "unbounded":
        st.warning(
            "Le problème est non borné : la fonction objectif "
            "peut augmenter sans limite."
        )

    elif statut == "iteration_limit":
        st.warning(
            "Le nombre maximal d'itérations a été atteint."
        )

    st.write("**Statut :**", statut)

    st.write(
        "**Explication :**",
        resultat.get(
            "message",
            "Aucune explication disponible."
        )
    )

    st.stop()


# --------------------------------------------------
# 5. PRÉPARATION ET VALIDATION DES DONNÉES
# --------------------------------------------------

try:
    A = np.asarray(A, dtype=float)
    b = np.asarray(b, dtype=float)
    c = np.asarray(c, dtype=float)
    solution = np.asarray(
        resultat["solution"],
        dtype=float
    )

except (ValueError, TypeError, KeyError):
    st.error("Les données enregistrées sont incorrectes.")
    st.stop()


if A.ndim != 2 or b.ndim != 1 or c.ndim != 1:
    st.error("Les dimensions des données sont incorrectes.")
    st.stop()


nb_variables = len(c)
nb_contraintes = len(b)

if nb_variables == 0 or nb_contraintes == 0:
    st.error(
        "Le problème doit contenir des variables et des contraintes."
    )
    st.stop()


if A.shape != (nb_contraintes, nb_variables):
    st.error(
        "Les dimensions de la matrice A ne correspondent pas "
        "au nombre de variables et de contraintes."
    )
    st.stop()


if solution.ndim != 1 or len(solution) != nb_variables:
    st.error(
        "Les dimensions de la solution ne correspondent pas au problème."
    )
    st.stop()


if not (
    np.all(np.isfinite(A))
    and np.all(np.isfinite(b))
    and np.all(np.isfinite(c))
    and np.all(np.isfinite(solution))
):
    st.error("Les données contiennent des valeurs non finies.")
    st.stop()


# --------------------------------------------------
# 6. NORMALISATION DES RELATIONS
# --------------------------------------------------

def normaliser_relation(relation):

    correspondances = {
        "≤": "<=",
        "<=": "<=",
        "≥": ">=",
        ">=": ">=",
        "=": "=",
        "==": "="
    }

    return correspondances.get(
        str(relation).strip(),
        None
    )


if relations is None:
    st.error("Les relations des contraintes sont absentes.")
    st.stop()

if isinstance(relations, str):
    st.error(
        "Les relations doivent être fournies sous forme de liste."
    )
    st.stop()

if len(relations) != nb_contraintes:
    st.error(
        "Le nombre de relations ne correspond pas "
        "au nombre de contraintes."
    )
    st.stop()


relations = [
    normaliser_relation(r)
    for r in relations
]

if any(r is None for r in relations):
    st.error(
        "Une ou plusieurs relations de contraintes sont invalides."
    )
    st.stop()


# --------------------------------------------------
# 7. CALCULS
# --------------------------------------------------

utilisation = A @ solution

# Recalcul de la fonction objectif
objectif = float(np.dot(c, solution))

# Tolérance numérique
tolerance = 1e-7

contraintes_satisfaites = []
tolerances_contraintes = []

for i in range(nb_contraintes):

    tolerance_i = tolerance * max(
        1.0,
        abs(float(b[i])),
        abs(float(utilisation[i]))
    )

    tolerances_contraintes.append(tolerance_i)

    if relations[i] == "<=":

        satisfaite = (
            utilisation[i] <= b[i] + tolerance_i
        )

    elif relations[i] == ">=":

        satisfaite = (
            utilisation[i] >= b[i] - tolerance_i
        )

    else:

        satisfaite = (
            abs(utilisation[i] - b[i]) <= tolerance_i
        )

    contraintes_satisfaites.append(satisfaite)


nombre_satisfaites = sum(contraintes_satisfaites)

# Écart entre le second membre et la valeur calculée
ecarts = b - utilisation


# --------------------------------------------------
# 8. CONSTRUCTION DE L'EXPRESSION OBJECTIF
# --------------------------------------------------

def construire_expression_objectif(coefficients):

    termes = []

    for i, coefficient in enumerate(coefficients):

        coefficient = float(coefficient)

        if abs(coefficient) < 1e-12:
            continue

        valeur = format_nombre(abs(coefficient))
        variable = f"X_{{{i + 1}}}"

        if not termes:

            signe = "-" if coefficient < 0 else ""
            termes.append(f"{signe}{valeur}{variable}")

        else:

            signe = " - " if coefficient < 0 else " + "
            termes.append(f"{signe}{valeur}{variable}")

    if not termes:
        return "Z = 0"

    return "Z = " + "".join(termes)


# --------------------------------------------------
# 9. RÉSUMÉ DE LA SOLUTION
# --------------------------------------------------

st.success("Une solution optimale a été trouvée !")

st.subheader("1. Résumé de la solution")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Valeur optimale de Z",
        format_nombre(objectif)
    )

with col2:
    st.metric(
        "Nombre de variables",
        nb_variables
    )

with col3:
    st.metric(
        "Nombre de contraintes",
        nb_contraintes
    )

with col4:
    st.metric(
        "Contraintes satisfaites",
        f"{nombre_satisfaites}/{nb_contraintes}"
    )


if nombre_satisfaites == nb_contraintes:
    st.success("Toutes les contraintes sont satisfaites.")
else:
    st.error(
        "Attention : certaines contraintes ne sont pas satisfaites."
    )


# --------------------------------------------------
# 10. VALEURS DES VARIABLES
# --------------------------------------------------

st.divider()
st.subheader("2. Valeurs optimales des variables")

donnees_variables = pd.DataFrame({
    "Variable": [
        f"X{i + 1}" for i in range(nb_variables)
    ],
    "Coefficient objectif": c,
    "Valeur optimale": solution
})

st.dataframe(
    donnees_variables.style.format({
        "Coefficient objectif": format_nombre,
        "Valeur optimale": format_nombre
    }),
    use_container_width=True,
    hide_index=True
)


# Graphique des variables

donnees_graphique_variables = donnees_variables.copy()

donnees_graphique_variables["Valeur affichée"] = [
    format_nombre(v) for v in solution
]

fig_variables = px.bar(
    donnees_graphique_variables,
    x="Variable",
    y="Valeur optimale",
    text="Valeur affichée",
    title="Valeurs optimales des variables",
    color="Variable"
)

fig_variables.update_traces(
    textposition="outside"
)

fig_variables.update_layout(
    yaxis_title="Valeur",
    xaxis_title="Variables",
    showlegend=False
)

st.plotly_chart(
    fig_variables,
    use_container_width=True
)


# --------------------------------------------------
# 11. ANALYSE DE LA FONCTION OBJECTIF
# --------------------------------------------------

st.divider()
st.subheader("3. Analyse de la fonction objectif")

expression = construire_expression_objectif(c)

st.write("**Fonction objectif :**")
st.latex(expression)


termes = [
    f"({format_nombre(c[i])} × {format_nombre(solution[i])})"
    for i in range(nb_variables)
]

st.write("**Calcul avec la solution optimale :**")

st.write(
    " + ".join(termes)
    + f" = {format_nombre(objectif)}"
)


# Contributions des variables

contributions = c * solution

donnees_contributions = pd.DataFrame({
    "Variable": [
        f"X{i + 1}" for i in range(nb_variables)
    ],
    "Contribution à Z": contributions,
    "Valeur affichée": [
        format_nombre(v) for v in contributions
    ]
})

fig_contributions = px.bar(
    donnees_contributions,
    x="Variable",
    y="Contribution à Z",
    title="Contribution de chaque variable à la fonction objectif",
    text="Valeur affichée"
)

fig_contributions.update_traces(
    textposition="outside"
)

st.plotly_chart(
    fig_contributions,
    use_container_width=True
)


# --------------------------------------------------
# 12. ANALYSE DES CONTRAINTES
# --------------------------------------------------

st.divider()
st.subheader("4. Analyse des contraintes et des ressources")

donnees_ressources = pd.DataFrame({

    "Contrainte": [
        f"Contrainte {i + 1}"
        for i in range(nb_contraintes)
    ],

    "Relation": relations,

    "Second membre": b,

    "Valeur calculée": utilisation,

    "Écart (b - Ax)": ecarts,

    "Satisfaite": [
        "Oui" if valeur else "Non"
        for valeur in contraintes_satisfaites
    ]
})


st.dataframe(
    donnees_ressources.style.format({
        "Second membre": format_nombre,
        "Valeur calculée": format_nombre,
        "Écart (b - Ax)": format_nombre
    }),
    use_container_width=True,
    hide_index=True
)

st.caption(
    "L'écart correspond à b - Ax. Son interprétation dépend "
    "du sens de la contrainte."
)


# --------------------------------------------------
# 13. GRAPHIQUE DES RESSOURCES
# --------------------------------------------------

donnees_graphique = pd.DataFrame({

    "Contrainte": [
        f"C{i + 1}"
        for i in range(nb_contraintes)
    ],

    "Second membre": b,

    "Valeur calculée": utilisation
})


donnees_graphique_long = donnees_graphique.melt(
    id_vars="Contrainte",
    value_vars=[
        "Second membre",
        "Valeur calculée"
    ],
    var_name="Type",
    value_name="Valeur"
)

donnees_graphique_long["Valeur affichée"] = [
    format_nombre(v)
    for v in donnees_graphique_long["Valeur"]
]


fig_ressources = px.bar(
    donnees_graphique_long,
    x="Contrainte",
    y="Valeur",
    color="Type",
    barmode="group",
    title="Comparaison des seconds membres et des valeurs calculées",
    text="Valeur affichée"
)

fig_ressources.update_traces(
    textposition="outside"
)

st.plotly_chart(
    fig_ressources,
    use_container_width=True
)


# --------------------------------------------------
# 14. INTERPRÉTATION AUTOMATIQUE
# --------------------------------------------------

st.divider()
st.subheader("5. Interprétation de la solution")

st.write(
    "Pour optimiser la fonction objectif, l'algorithme "
    "recommande les valeurs suivantes :"
)

for i, valeur in enumerate(solution):

    st.write(
        f"- **X{i + 1} = {format_nombre(valeur)}**"
    )


st.write(
    f"La valeur optimale de la fonction objectif est "
    f"**Z = {format_nombre(objectif)}**."
)

st.write("**Analyse des contraintes :**")


for i in range(nb_contraintes):

    relation = relations[i]
    ecart = float(ecarts[i])
    tolerance_i = tolerances_contraintes[i]

    if not contraintes_satisfaites[i]:

        st.error(
            f"Contrainte {i + 1} : non satisfaite."
        )

    elif relation == "<=":

        if abs(ecart) <= tolerance_i:

            st.write(
                f"- Contrainte {i + 1} : contrainte saturée, "
                "la ressource est entièrement utilisée."
            )

        else:

            st.write(
                f"- Contrainte {i + 1} : il reste "
                f"{format_nombre(ecart)} unité(s) de ressource."
            )

    elif relation == ">=":

        if abs(ecart) <= tolerance_i:

            st.write(
                f"- Contrainte {i + 1} : minimum exigé atteint exactement."
            )

        else:

            st.write(
                f"- Contrainte {i + 1} : le minimum est dépassé de "
                f"{format_nombre(abs(ecart))} unité(s)."
            )

    else:

        st.write(
            f"- Contrainte {i + 1} : égalité satisfaite."
        )


# --------------------------------------------------
# 15. EXPORT DES RÉSULTATS
# --------------------------------------------------

st.divider()
st.subheader("6. Exporter les résultats")

# Export des données numériques uniquement
csv_variables = donnees_variables.to_csv(
    index=False
).encode("utf-8-sig")

csv_ressources = donnees_ressources.to_csv(
    index=False
).encode("utf-8-sig")


col1, col2 = st.columns(2)

with col1:

    st.download_button(
        "📥 Télécharger les variables (CSV)",
        data=csv_variables,
        file_name="solution_optimale.csv",
        mime="text/csv"
    )

with col2:

    st.download_button(
        "📥 Télécharger l'analyse des contraintes (CSV)",
        data=csv_ressources,
        file_name="analyse_contraintes.csv",
        mime="text/csv"
    )
