
import streamlit as st
import numpy as np
import sys
from pathlib import Path

# --------------------------------------------------
# 1. IMPORTS DU PROJET
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.visualization.graph import creer_graphique
from src.utils.formatting import format_nombre


# --------------------------------------------------
# 2. CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Graphique - Optimiseur Simplexe",
    page_icon="📈",
    layout="wide"
)

st.title("📈 Visualisation graphique")

st.write(
    "Représentation des contraintes et de la région réalisable."
)

st.divider()


# --------------------------------------------------
# 3. VÉRIFICATION DU PROBLÈME
# --------------------------------------------------

if "probleme_A" not in st.session_state:

    st.warning(
        "Aucun problème enregistré. "
        "Commencez par saisir un problème dans Formulation mathématique."
    )

    st.stop()


A = np.asarray(st.session_state["probleme_A"], dtype=float)
b = np.asarray(st.session_state["probleme_b"], dtype=float)
c = np.asarray(st.session_state["probleme_c"], dtype=float)

relations = st.session_state.get("probleme_relations")

if len(c) != 2:

    st.warning(
        "La visualisation graphique nécessite exactement "
        "deux variables de décision."
    )

    st.stop()


# --------------------------------------------------
# 4. RÉCUPÉRATION DE LA SOLUTION
# --------------------------------------------------

solution = None

resultat = st.session_state.get("resultat_simplexe")

if resultat is not None and resultat.get("status") == "optimal":

    solution = np.asarray(
        resultat["solution"],
        dtype=float
    )

    if solution.size != 2:
        solution = None


# --------------------------------------------------
# 5. CONSTRUCTION DU GRAPHIQUE
# --------------------------------------------------

try:

    fig, sommets = creer_graphique(
        A,
        b,
        c=c,
        solution=solution,
        relations=relations
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.divider()


    # --------------------------------------------------
    # 6. AFFICHAGE DES SOMMETS
    # --------------------------------------------------

    st.subheader("Coordonnées des sommets réalisables")

    if sommets:

        donnees = []

        for i, point in enumerate(sommets):

            valeur = float(np.dot(c, point))

            donnees.append({
                "Sommet": f"S{i + 1}",
                "X1": format_nombre(point[0]),
                "X2": format_nombre(point[1]),
                "Valeur de Z": format_nombre(valeur)
            })

        st.dataframe(
            donnees,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.warning(
            "Aucun sommet réalisable n'a été détecté. "
            "Vérifiez les contraintes de votre problème."
        )


    # --------------------------------------------------
    # 7. AFFICHAGE DE LA SOLUTION OPTIMALE
    # --------------------------------------------------

    if solution is not None:

        st.success("Solution optimale disponible.")

        col1, col2, col3 = st.columns(3)

        with col1:

            st.metric(
                "X1 optimal",
                format_nombre(solution[0])
            )

        with col2:

            st.metric(
                "X2 optimal",
                format_nombre(solution[1])
            )

        with col3:

            st.metric(
                "Z maximal",
                format_nombre(resultat["objectif"])
            )

    else:

        st.info(
            "Aucune solution optimale disponible. "
            "Résolvez le problème dans le module Formulation "
            "pour afficher son point optimal."
        )

except (ValueError, ArithmeticError) as erreur:

    st.error(f"Impossible de construire le graphique : {erreur}")

except Exception as erreur:

    st.error(f"Une erreur inattendue est survenue : {erreur}")
