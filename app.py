
import streamlit as st

# Configuration générale
st.set_page_config(
    page_title="Optimiseur Simplexe",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Style CSS
st.markdown("""
<style>
    .main-title {
        font-size: 38px;
        font-weight: 800;
        color: #2563EB;
    }

    .subtitle {
        font-size: 17px;
        color: #64748b;
    }

    .info-card {
        background-color: rgba(100, 116, 139, 0.10);
        padding: 22px;
        border-radius: 12px;
        border: 1px solid rgba(100, 116, 139, 0.25);
    }
</style>
""", unsafe_allow_html=True)

# Menu latéral
with st.sidebar:
    st.title("📊 Optimiseur")
    st.caption("Programmation linéaire")

    st.divider()

    st.markdown("### Navigation")
    st.info("Utilisez les pages du menu pour explorer les modules.")

    st.divider()

    st.markdown("### À propos")
    st.write("Application pédagogique de résolution par la méthode du simplexe.")
    st.caption("Version 1.0.0")

# En-tête
st.markdown(
    '<div class="main-title">Optimiseur Simplexe</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Plateforme interactive de programmation linéaire</div>',
    unsafe_allow_html=True
)

st.write("")

st.success("Bienvenue dans votre environnement d'optimisation mathématique !")

# Présentation
st.header("Tableau de bord")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Méthode principale", "Simplexe")

with col2:
    st.metric("Visualisation", "Graphique")

with col3:
    st.metric("Calculs", "Matriciels")

st.divider()

# Présentation des modules
st.header("Nos modules")

col1, col2 = st.columns(2)

with col1:
    with st.container(border=True):
        st.subheader("📝 Formulation")
        st.write(
            "Définir une fonction objectif, "
            "des variables et des contraintes."
        )

    with st.container(border=True):
        st.subheader("📈 Visualisation graphique")
        st.write(
            "Représenter les contraintes et "
            "visualiser la région réalisable."
        )

    with st.container(border=True):
        st.subheader("🏆 Résultats")
        st.write(
            "Consulter la solution optimale "
            "et la valeur de la fonction objectif."
        )

with col2:
    with st.container(border=True):
        st.subheader("🔢 Matrices")
        st.write(
            "Afficher les matrices et les tableaux "
            "utilisés par le simplexe."
        )

    with st.container(border=True):
        st.subheader("🔄 Itérations")
        st.write(
            "Suivre chaque étape de l'algorithme "
            "et comprendre les opérations de pivot."
        )

    with st.container(border=True):
        st.subheader("📚 Explications")
        st.write(
            "Comprendre les notions mathématiques "
            "et les étapes de résolution."
        )

st.divider()

st.header("Commencer")

st.write(
    "Rendez-vous dans le menu latéral pour accéder "
    "aux différents modules de l'application."
)

st.info(
    "Premier exemple prévu : optimisation de la production "
    "de nougats, conformément au sujet du projet."
)

st.caption("Optimiseur Simplexe — Projet de programmation linéaire")
