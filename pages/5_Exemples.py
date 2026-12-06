
import sys
from pathlib import Path

import streamlit as st
import pandas as pd
import numpy as np

# --------------------------------------------------
# 1. CONFIGURATION DES IMPORTATIONS
# --------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.utils.formatting import format_nombre
from src.utils.examples import EXEMPLES
from src.core.simplex import simplex
from src.core.validation import valider_probleme


# --------------------------------------------------
# 2. CONFIGURATION DE LA PAGE
# --------------------------------------------------

st.set_page_config(
    page_title="Exemples",
    page_icon="📚",
    layout="wide"
)

st.title("📚 Bibliothèque d'exemples")

st.write(
    "Choisissez un problème prédéfini pour découvrir "
    "la programmation linéaire et tester le simplexe en deux phases."
)


# --------------------------------------------------
# 3. SÉLECTION DE L'EXEMPLE
# --------------------------------------------------

if not EXEMPLES:
    st.error("Aucun exemple n'est disponible.")
    st.stop()

nom_exemple = st.selectbox(
    "Choisissez un problème",
    list(EXEMPLES.keys())
)

exemple = EXEMPLES[nom_exemple]


# --------------------------------------------------
# 4. EXTRACTION ET VÉRIFICATION DES DONNÉES
# --------------------------------------------------

try:
    c = np.asarray(exemple["c"], dtype=float)
    A = np.asarray(exemple["A"], dtype=float)
    b = np.asarray(exemple["b"], dtype=float)

    relations = exemple.get("relations", ["<="] * len(b))

    variables = exemple["variables"]
    contraintes = exemple["contraintes"]
    description = exemple["description"]

    if c.ndim != 1 or A.ndim != 2 or b.ndim != 1:
        raise ValueError("Les dimensions des données sont incorrectes.")

    if A.shape != (len(b), len(c)):
        raise ValueError(
            "La matrice A ne correspond pas aux dimensions de c et b."
        )

    if len(variables) != len(c):
        raise ValueError(
            "Le nombre de désignations doit correspondre aux variables."
        )

    if len(contraintes) != len(b):
        raise ValueError(
            "Le nombre de contraintes affichées ne correspond pas aux données."
        )

    if len(relations) != len(b):
        raise ValueError(
            "Le nombre de relations doit correspondre aux contraintes."
        )

except (KeyError, TypeError, ValueError) as erreur:
    st.error(f"Les données de cet exemple sont incorrectes : {erreur}")
    st.stop()


# --------------------------------------------------
# 5. VALIDATION MATHÉMATIQUE
# --------------------------------------------------

erreurs = valider_probleme(
    c,
    A,
    b,
    relations=relations
)

if erreurs:
    st.error("Les données de cet exemple sont invalides :")

    for erreur in erreurs:
        st.write(f"- {erreur}")

    st.stop()


# --------------------------------------------------
# 6. PRÉSENTATION DU PROBLÈME
# --------------------------------------------------

st.divider()
st.subheader("1. Présentation du problème")

st.write(description)


# --------------------------------------------------
# 7. FONCTION OBJECTIF
# --------------------------------------------------

st.subheader("2. Fonction objectif")


def construire_objectif(coefficients):
    expression = []

    for i, coefficient in enumerate(coefficients):
        valeur = format_nombre(abs(coefficient))
        variable = f"X_{{{i + 1}}}"

        if i == 0:
            signe = "-" if coefficient < 0 else ""
        else:
            signe = " - " if coefficient < 0 else " + "

        expression.append(f"{signe}{valeur}{variable}")

    return "Z = " + "".join(expression)


st.latex(construire_objectif(c))


# --------------------------------------------------
# 8. CONTRAINTES
# --------------------------------------------------

st.subheader("3. Contraintes")

for contrainte in contraintes:
    st.write(f"- {contrainte}")

st.write("Toutes les variables sont positives ou nulles.")


# --------------------------------------------------
# 9. DONNÉES MATHÉMATIQUES
# --------------------------------------------------

st.subheader("4. Données mathématiques")

df_variables = pd.DataFrame({
    "Variable": [
        f"X{i + 1}" for i in range(len(c))
    ],
    "Désignation": variables,
    "Coefficient objectif": c
})

st.write("**Variables de décision**")

st.dataframe(
    df_variables,
    use_container_width=True,
    hide_index=True
)

df_contraintes = pd.DataFrame(
    A,
    columns=[f"X{i + 1}" for i in range(len(c))]
)

df_contraintes["Relation"] = relations
df_contraintes["Second membre"] = b

st.write("**Matrice des contraintes**")

st.dataframe(
    df_contraintes,
    use_container_width=True,
    hide_index=True
)


# --------------------------------------------------
# 10. CHARGEMENT ET RÉSOLUTION
# --------------------------------------------------

st.divider()
st.subheader("5. Résolution du problème")

if st.button(
    "🚀 Charger et résoudre ce problème",
    type="primary",
    use_container_width=True
):

    # Éviter de conserver un ancien résultat en cas d'échec.
    cles_resultats = [
        "probleme_c",
        "probleme_A",
        "probleme_b",
        "probleme_relations",
        "resultat_simplexe",
        "nom_exemple"
    ]

    for cle in cles_resultats:
        st.session_state.pop(cle, None)

    try:
        resultat = simplex(
            c,
            A,
            b,
            relations=relations
        )

        statut = resultat.get("status")

        if statut in ("optimal", "infeasible", "unbounded"):

            # --------------------------------------
            # Enregistrement du problème
            # --------------------------------------

            st.session_state["probleme_c"] = c.copy()
            st.session_state["probleme_A"] = A.copy()
            st.session_state["probleme_b"] = b.copy()
            st.session_state["probleme_relations"] = list(relations)

            st.session_state["resultat_simplexe"] = resultat
            st.session_state["nom_exemple"] = nom_exemple

            # --------------------------------------
            # Synchronisation avec Formulation
            # --------------------------------------

            st.session_state["form_n_data"] = len(c)
            st.session_state["form_m_data"] = len(b)

            st.session_state["objectif_j_data"] = c.tolist()
            st.session_state["a_i_j_data"] = A.tolist()
            st.session_state["relation_i_data"] = list(relations)
            st.session_state["b_i_data"] = b.tolist()

            cles_widgets = [
                "form_n_widget",
                "form_m_widget",
                "objectif_j_widget",
                "a_i_j_widget",
                "relation_i_widget",
                "b_i_widget"
            ]

            for cle in cles_widgets:
                st.session_state.pop(cle, None)

            # --------------------------------------
            # Affichage des résultats
            # --------------------------------------

            if statut == "optimal":

                st.success(
                    "Problème chargé et résolu avec succès !"
                )

                st.metric(
                    "Valeur optimale de Z",
                    format_nombre(resultat["objectif"])
                )

                st.write("**Solution optimale :**")

                solution = resultat.get("solution", [])

                colonnes = st.columns(min(len(solution), 4))

                for i, valeur in enumerate(solution):
                    with colonnes[i % len(colonnes)]:
                        st.metric(
                            f"X{i + 1}",
                            format_nombre(valeur)
                        )

                st.info(
                    "Tu peux maintenant consulter les pages "
                    "Graphique, Tableau simplexe et Résultats."
                )

            elif statut == "infeasible":

                st.error(
                    "Ce problème est irréalisable : aucune solution "
                    "ne satisfait toutes les contraintes."
                )

            elif statut == "unbounded":

                st.error(
                    "Ce problème est non borné : la fonction objectif "
                    "peut augmenter sans limite."
                )

        else:

            st.warning(
                resultat.get(
                    "message",
                    "La résolution n'a pas abouti."
                )
            )

    except Exception as erreur:
        st.error(
            f"Une erreur est survenue pendant la résolution : {erreur}"
        )


# --------------------------------------------------
# 11. INFORMATIONS SUR L'EXEMPLE CHARGÉ
# --------------------------------------------------

if st.session_state.get("nom_exemple") == nom_exemple:

    st.divider()

    st.caption(
        f"Exemple actuellement chargé : {nom_exemple}"
    )
