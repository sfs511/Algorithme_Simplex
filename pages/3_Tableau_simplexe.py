
import sys
from pathlib import Path

import streamlit as st
import pandas as pd
import numpy as np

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
    page_title="Tableau du simplexe",
    page_icon="📋",
    layout="wide"
)

st.title("📋 Déroulement de l'algorithme du simplexe")

st.write(
    "Visualisez les tableaux successifs, les variables entrantes "
    "et sortantes ainsi que les opérations de pivot des deux phases."
)


# --------------------------------------------------
# 3. RÉCUPÉRATION DES DONNÉES
# --------------------------------------------------

A = st.session_state.get("probleme_A")
b = st.session_state.get("probleme_b")
c = st.session_state.get("probleme_c")
resultat = st.session_state.get("resultat_simplexe")

if A is None or b is None or c is None:
    st.warning(
        "Aucun problème disponible. Rendez-vous dans Formulation "
        "pour saisir et résoudre un problème."
    )
    st.stop()

if resultat is None:
    st.info(
        "Résolvez d'abord le problème dans la page Formulation."
    )
    st.stop()

historique = resultat.get("historique", [])

if not historique:
    st.warning(
        "Aucun historique d'itérations n'a été enregistré "
        "par le solveur. Il n'y a pas de tableau à afficher."
    )
    st.stop()

nb_variables = len(c)
nb_contraintes = len(b)


# --------------------------------------------------
# 4. NORMALISATION DES PHASES
# --------------------------------------------------

def normaliser_phase(phase):
    """Convertit les différentes représentations d'une phase."""

    if isinstance(phase, str):
        valeur = phase.strip().lower()

        if valeur in ("phase 1", "phase1", "1"):
            return 1

        if valeur in ("phase 2", "phase2", "2"):
            return 2

    try:
        return int(phase)
    except (TypeError, ValueError, OverflowError):
        return phase


def description_phase(phase):
    """Retourne le nom lisible d'une phase."""

    phase = normaliser_phase(phase)

    if phase == 1:
        return "Phase 1"

    if phase == 2:
        return "Phase 2"

    return f"Phase {phase}"


# --------------------------------------------------
# 5. GESTION DES NOMS DES VARIABLES
# --------------------------------------------------

def noms_variables_etape(etape):
    """Récupère les noms enregistrés par le solveur."""

    noms = etape.get("noms_variables")

    if noms is not None and len(noms) > 0:
        return list(noms)

    # Compatibilité avec les anciens historiques
    return (
        [f"X{i + 1}" for i in range(nb_variables)]
        + [f"E{i + 1}" for i in range(nb_contraintes)]
    )


def nom_variable(indice, noms):
    """Convertit un indice en nom de variable."""

    if indice is None:
        return "Non définie"

    if isinstance(indice, str):
        return indice

    try:
        indice = int(indice)
    except (TypeError, ValueError, OverflowError):
        return str(indice)

    if 0 <= indice < len(noms):
        return noms[indice]

    return f"Variable {indice}"


# --------------------------------------------------
# 6. AFFICHAGE DU TABLEAU
# --------------------------------------------------

def afficher_tableau(etape):

    if "tableau" not in etape:
        st.error("Le tableau de cette étape est introuvable.")
        return

    try:
        tableau = np.asarray(
            etape["tableau"],
            dtype=float
        )
    except (TypeError, ValueError):
        st.error("Impossible de lire les données du tableau.")
        return

    if tableau.ndim != 2 or tableau.shape[1] < 1:
        st.error("Le format du tableau enregistré est incorrect.")
        return

    if not np.all(np.isfinite(tableau)):
        st.error("Le tableau contient des valeurs non finies.")
        return

    base = etape.get("base", [])
    noms = noms_variables_etape(etape)

    # Dernière colonne = second membre
    nombre_colonnes_variables = tableau.shape[1] - 1

    colonnes = noms[:nombre_colonnes_variables].copy()

    while len(colonnes) < nombre_colonnes_variables:
        colonnes.append(f"V{len(colonnes) + 1}")

    colonnes.append("b")

    # Noms des lignes
    noms_lignes = []

    for i in range(tableau.shape[0]):

        if i == tableau.shape[0] - 1:
            noms_lignes.append("Z")

        elif i < len(base):
            noms_lignes.append(
                nom_variable(base[i], noms)
            )

        else:
            noms_lignes.append(f"Ligne {i + 1}")

    df = pd.DataFrame(
        tableau,
        index=noms_lignes,
        columns=colonnes
    )

    st.dataframe(
        df.style.format(format_nombre),
        use_container_width=True
    )


# --------------------------------------------------
# 7. SÉLECTION DE L'ITÉRATION
# --------------------------------------------------

st.divider()
st.subheader("Historique des itérations")


def description_etape(i):

    etape = historique[i]

    phase = description_phase(
        etape.get("phase", 2)
    )

    numero = etape.get("iteration", i)

    return f"{phase} — Itération {numero}"


numero_etape = st.select_slider(
    "Sélectionnez une étape de résolution",
    options=list(range(len(historique))),
    format_func=description_etape
)

etape = historique[numero_etape]

phase = normaliser_phase(
    etape.get("phase", 2)
)

st.divider()


# --------------------------------------------------
# 8. INFORMATIONS GÉNÉRALES
# --------------------------------------------------

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Étape affichée",
        numero_etape + 1
    )

with col2:
    st.metric(
        "Nombre total d'étapes",
        len(historique)
    )

with col3:
    st.metric(
        "Statut final",
        resultat.get("status", "Inconnu")
    )


# --------------------------------------------------
# 9. EXPLICATION DE LA PHASE
# --------------------------------------------------

if phase == 1:

    st.info(
        "**🔵 PHASE 1 — Recherche d'une solution réalisable**\n\n"
        "L'algorithme cherche à éliminer les variables artificielles "
        "et à obtenir une solution qui respecte toutes les contraintes."
    )

elif phase == 2:

    st.success(
        "**🟢 PHASE 2 — Optimisation**\n\n"
        "L'algorithme optimise la fonction objectif pour rechercher "
        "la meilleure solution réalisable."
    )

else:

    st.info(
        f"Phase {phase} de l'algorithme."
    )


# --------------------------------------------------
# 10. AFFICHAGE DU TABLEAU SÉLECTIONNÉ
# --------------------------------------------------

st.subheader("Tableau du simplexe")

afficher_tableau(etape)


# --------------------------------------------------
# 11. EXPLICATION DU PIVOT
# --------------------------------------------------

st.divider()
st.subheader("Explication de l'itération")

noms = noms_variables_etape(etape)

variable_entrante = etape.get("variable_entrante")
variable_sortante = etape.get("variable_sortante")
pivot = etape.get("pivot")

col1, col2 = st.columns(2)

with col1:

    if variable_entrante is not None:
        st.write(
            "**Variable entrante :**",
            nom_variable(variable_entrante, noms)
        )
    else:
        st.write("**Variable entrante :** aucune")


with col2:

    if variable_sortante is not None:
        st.write(
            "**Variable sortante :**",
            nom_variable(variable_sortante, noms)
        )
    else:
        st.write("**Variable sortante :** aucune")


if pivot is not None:

    st.metric(
        "Valeur du pivot",
        format_nombre(pivot)
    )

else:

    st.write("**Pivot :** aucun pivot enregistré")


# --------------------------------------------------
# 12. EXPLICATION DU TYPE D'ÉTAPE
# --------------------------------------------------

premiere_etape_phase = (
    numero_etape == 0
    or normaliser_phase(
        historique[numero_etape - 1].get("phase", 2)
    ) != phase
)

if premiere_etape_phase:

    st.info(
        f"Ce tableau représente le tableau initial de la "
        f"{description_phase(phase)}."
    )

elif variable_entrante is not None:

    st.success(
        "Une opération de pivot a été effectuée pour transformer "
        "la base et améliorer la solution."
    )

else:

    st.info(
        "Cette étape ne contient pas d'opération de pivot supplémentaire."
    )


# --------------------------------------------------
# 13. RÉSULTAT FINAL
# --------------------------------------------------

if numero_etape == len(historique) - 1:

    st.divider()
    st.subheader("Résultat final de la résolution")

    statut = resultat.get("status")

    if statut == "optimal":

        st.success("Une solution optimale a été trouvée.")

        objectif = resultat.get("objectif")

        st.metric(
            "Valeur optimale de la fonction objectif",
            format_nombre(objectif)
            if objectif is not None
            else "Non disponible"
        )

        solution = resultat.get("solution")

        if solution is not None:

            solution = np.asarray(
                solution,
                dtype=float
            ).reshape(-1)

            if solution.size > 0:

                st.write("**Valeurs des variables de décision :**")

                nombre_colonnes = min(len(solution), 4)

                colonnes = st.columns(nombre_colonnes)

                for i, valeur in enumerate(solution):

                    with colonnes[i % nombre_colonnes]:

                        st.metric(
                            f"X{i + 1}",
                            format_nombre(valeur)
                        )

    elif statut == "infeasible":

        st.error(
            "Le problème est irréalisable : aucune solution ne satisfait "
            "simultanément toutes les contraintes."
        )

    elif statut == "unbounded":

        st.error(
            "Le problème est non borné : la fonction objectif peut "
            "continuer à s'améliorer sans limite."
        )

    elif statut == "iteration_limit":

        st.warning(
            "Le nombre maximal d'itérations a été atteint."
        )

    else:

        st.warning(
            resultat.get(
                "message",
                "La résolution n'a pas abouti."
            )
        )
