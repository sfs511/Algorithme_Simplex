
import streamlit as st
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.core.simplex import simplex
from src.core.validation import valider_probleme
from src.utils.formatting import format_nombre


# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Formulation du problème",
    page_icon="📝",
    layout="wide"
)

st.title("📝 Formulation du problème")

st.write(
    "Définissez votre fonction objectif et vos contraintes "
    "pour résoudre votre problème de programmation linéaire."
)

st.info(
    "Le solveur prend en charge les contraintes ≤, ≥ et =, "
    "avec des seconds membres positifs ou négatifs."
)


# --------------------------------------------------
# 2. CONSERVATION DES DONNÉES
# --------------------------------------------------

# Les clés *_data ne sont jamais utilisées directement
# par les widgets : elles conservent les données entre pages.

def initialiser_donnee(cle, valeur):
    if cle not in st.session_state:
        st.session_state[cle] = valeur


def synchroniser_donnee(cle_donnee, cle_widget):
    """Copie la valeur d'un widget dans une clé persistante."""
    st.session_state[cle_donnee] = st.session_state[cle_widget]


def preparer_widget(cle_donnee, cle_widget, valeur_defaut):
    """Restaure la valeur persistante avant l'affichage du widget."""
    initialiser_donnee(cle_donnee, valeur_defaut)

    if cle_widget not in st.session_state:
        st.session_state[cle_widget] = st.session_state[cle_donnee]


initialiser_donnee("form_n_data", 2)
initialiser_donnee("form_m_data", 3)


# --------------------------------------------------
# 3. DIMENSIONS DU PROBLÈME
# --------------------------------------------------

st.subheader("1. Dimensions du problème")

col1, col2 = st.columns(2)

preparer_widget("form_n_data", "form_n_widget", 2)
preparer_widget("form_m_data", "form_m_widget", 3)

with col1:
    n = st.number_input(
        "Nombre de variables de décision",
        min_value=1,
        max_value=10,
        step=1,
        key="form_n_widget",
        on_change=synchroniser_donnee,
        args=("form_n_data", "form_n_widget")
    )

with col2:
    m = st.number_input(
        "Nombre de contraintes",
        min_value=1,
        max_value=20,
        step=1,
        key="form_m_widget",
        on_change=synchroniser_donnee,
        args=("form_m_data", "form_m_widget")
    )

n = int(n)
m = int(m)

st.divider()


# --------------------------------------------------
# 4. FONCTION OBJECTIF
# --------------------------------------------------

st.subheader("2. Fonction objectif")

st.write("Choisissez les coefficients de votre fonction objectif.")

c = []
colonnes_objectif = st.columns(n)

for j in range(n):

    cle_donnee = f"objectif_{j}_data"
    cle_widget = f"objectif_{j}_widget"

    valeur_defaut = 3.0 if j == 0 else 2.0

    preparer_widget(
        cle_donnee,
        cle_widget,
        valeur_defaut
    )

    with colonnes_objectif[j]:
        valeur = st.number_input(
            f"Coefficient X{j + 1}",
            key=cle_widget,
            on_change=synchroniser_donnee,
            args=(cle_donnee, cle_widget)
        )

    c.append(float(valeur))

expression = " + ".join(
    f"{format_nombre(c[j])} X{j + 1}"
    for j in range(n)
)

st.latex(r"\text{Maximiser } Z = " + expression)

st.divider()


# --------------------------------------------------
# 5. CONTRAINTES
# --------------------------------------------------

st.subheader("3. Contraintes")

st.caption(
    "Pour chaque contrainte, saisissez les coefficients, "
    "choisissez le signe et indiquez le second membre."
)

A = []
b = []
relations = []

for i in range(m):

    st.markdown(f"**Contrainte {i + 1}**")

    colonnes = st.columns(n + 2)
    coefficients = []

    for j in range(n):

        cle_donnee = f"a_{i}_{j}_data"
        cle_widget = f"a_{i}_{j}_widget"

        preparer_widget(
            cle_donnee,
            cle_widget,
            1.0
        )

        with colonnes[j]:
            valeur = st.number_input(
                f"X{j + 1}",
                key=cle_widget,
                on_change=synchroniser_donnee,
                args=(cle_donnee, cle_widget)
            )

        coefficients.append(float(valeur))

    # Relation de la contrainte
    cle_relation_donnee = f"relation_{i}_data"
    cle_relation_widget = f"relation_{i}_widget"

    preparer_widget(
        cle_relation_donnee,
        cle_relation_widget,
        "≤"
    )

    with colonnes[n]:
        relation = st.selectbox(
            "Relation",
            options=["≤", "≥", "="],
            key=cle_relation_widget,
            on_change=synchroniser_donnee,
            args=(cle_relation_donnee, cle_relation_widget)
        )

    # Second membre
    cle_b_donnee = f"b_{i}_data"
    cle_b_widget = f"b_{i}_widget"

    preparer_widget(
        cle_b_donnee,
        cle_b_widget,
        10.0
    )

    with colonnes[n + 1]:
        second_membre = st.number_input(
            "Second membre",
            key=cle_b_widget,
            on_change=synchroniser_donnee,
            args=(cle_b_donnee, cle_b_widget)
        )

    A.append(coefficients)
    relations.append(relation)
    b.append(float(second_membre))

    expression_contrainte = " + ".join(
        f"{format_nombre(coefficients[j])} X{j + 1}"
        for j in range(n)
    )

    symbole = (
        r"\leq" if relation == "≤"
        else r"\geq" if relation == "≥"
        else "="
    )

    st.latex(
        expression_contrainte
        + " "
        + symbole
        + " "
        + format_nombre(second_membre)
    )

st.divider()


# --------------------------------------------------
# 6. CONDITIONS SUR LES VARIABLES
# --------------------------------------------------

st.subheader("4. Conditions sur les variables")

st.write(
    "Toutes les variables de décision sont supposées positives ou nulles."
)

conditions = ", ".join(
    f"X_{{{j + 1}}} \\geq 0"
    for j in range(n)
)

st.latex(conditions)

st.divider()


# --------------------------------------------------
# 7. RÉSOLUTION
# --------------------------------------------------

if st.button(
    "🚀 Résoudre avec le simplexe",
    type="primary",
    use_container_width=True
):

    c_array = np.array(c, dtype=float)
    A_array = np.array(A, dtype=float)
    b_array = np.array(b, dtype=float)

    # Supprimer les anciens résultats avant une nouvelle résolution
    for cle in [
        "probleme_c",
        "probleme_A",
        "probleme_b",
        "probleme_relations",
        "resultat_simplexe"
    ]:
        st.session_state.pop(cle, None)

    # Vérification des données
    erreurs = valider_probleme(
        c_array,
        A_array,
        b_array,
        relations=relations
    )

    if erreurs:
        st.error("Le problème contient des erreurs :")

        for erreur in erreurs:
            st.write(f"- {erreur}")

    else:
        try:
            resultat = simplex(
                c_array,
                A_array,
                b_array,
                relations=relations
            )

            # Enregistrement du problème et du résultat
            st.session_state["probleme_c"] = c_array.copy()
            st.session_state["probleme_A"] = A_array.copy()
            st.session_state["probleme_b"] = b_array.copy()
            st.session_state["probleme_relations"] = relations.copy()
            st.session_state["resultat_simplexe"] = resultat

            st.subheader("5. Résultat de la résolution")

            statut = resultat.get("status")

            if statut == "optimal":

                st.success("Solution optimale trouvée !")

                col1, col2 = st.columns(2)

                with col1:
                    st.metric(
                        "Valeur optimale de Z",
                        format_nombre(resultat["objectif"])
                    )

                with col2:
                    st.metric("Statut", "Optimal")

                st.write("### Valeurs des variables")

                for j, valeur in enumerate(resultat["solution"]):
                    st.write(
                        f"**X{j + 1} = {format_nombre(valeur)}**"
                    )

                st.info(
                    "Vous pouvez maintenant consulter les autres pages "
                    "pour visualiser le graphique, le tableau du simplexe "
                    "et les résultats détaillés."
                )

            elif statut == "infeasible":

                st.error(
                    "Problème irréalisable : aucune solution "
                    "ne satisfait toutes les contraintes."
                )

            elif statut == "unbounded":

                st.warning(
                    "Le problème est non borné : "
                    "la fonction objectif peut augmenter indéfiniment."
                )

            elif statut == "iteration_limit":

                st.warning(
                    "Le nombre maximal d'itérations a été atteint."
                )

            else:

                st.error(
                    resultat.get(
                        "message",
                        "Une erreur est survenue pendant la résolution."
                    )
                )

        except (ValueError, ArithmeticError) as erreur:

            st.error(f"Erreur dans la résolution : {erreur}")

        except Exception as erreur:

            st.error(f"Erreur inattendue : {erreur}")
