# Application interactive de programmation linéaire — Méthode du simplexe

## 1. Présentation du projet

Cette application permet de résoudre et d'étudier des problèmes de programmation linéaire à l'aide de la méthode du simplexe.

Elle propose une interface interactive développée avec Python et Streamlit. L'utilisateur peut formuler un problème, visualiser graphiquement sa région réalisable, suivre les tableaux du simplexe et consulter les résultats de l'optimisation.

## 2. Fonctionnalités principales

- Saisie de la fonction objectif et des contraintes.
- Gestion des contraintes de type inférieur ou égal (≤), supérieur ou égal (≥) et égalité (=).
- Validation des données saisies.
- Résolution par la méthode du simplexe en deux phases.
- Détection des problèmes irréalisables et non bornés.
- Visualisation graphique des contraintes, sommets et région réalisable pour les problèmes à deux variables.
- Affichage des tableaux successifs du simplexe et des opérations de pivot.
- Présentation de la solution optimale et analyse des contraintes.
- Bibliothèque d'exemples prédéfinis.

## 3. Technologies utilisées

| Technologie | Utilisation |
|---|---|
| Python | Langage de programmation |
| Streamlit | Interface web interactive |
| NumPy | Calculs numériques |
| Pandas | Manipulation des tableaux |
| Plotly | Graphiques interactifs |

## 4. Structure du projet

```text
application_simplexe/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── pages/
│   ├── 1_Formulation.py
│   ├── 2_Graphique.py
│   ├── 3_Tableau_simplexe.py
│   ├── 4_Resultats.py
│   └── 5_Exemples.py
│
├── src/
│   ├── core/
│   │   ├── simplex.py
│   │   ├── standard_form.py
│   │   └── validation.py
│   │
│   ├── utils/
│   │   ├── examples.py
│   │   └── formatting.py
│   │
│   └── visualization/
│       ├── graph.py
│       └── charts.py
│
└── tests/
    ├── test_simplex.py
    ├── test_validation.py
    └── test_two_phases.py
```

## 5. Installation

### Prérequis

- Python installé sur l'ordinateur.
- Un terminal PowerShell ou équivalent.
- pip (gestionnaire de paquets Python).

### Étape 1 : Créer un environnement virtuel

```powershell
python -m venv .venv
```

### Étape 2 : Activer l'environnement virtuel

```powershell
.\.venv\Scripts\Activate.ps1
```

### Étape 3 : Installer les dépendances

```powershell
pip install -r requirements.txt
```

## 6. Lancement de l'application

Depuis le dossier principal du projet, exécuter :

```powershell
streamlit run app.py
```

L'application est accessible dans le navigateur à l'adresse :

http://localhost:8501

## 7. Utilisation de l'application

L'application comporte cinq modules :

1. **Formulation :** saisir les variables, la fonction objectif et les contraintes.
2. **Graphique :** visualiser le problème lorsque celui-ci comporte deux variables.
3. **Tableau du simplexe :** suivre les différentes itérations et les opérations de pivot.
4. **Résultats :** consulter la solution obtenue et l'analyse des contraintes.
5. **Exemples :** découvrir et résoudre des problèmes prédéfinis.

## 8. Exécution des tests

Pour lancer les tests individuellement :

```powershell
python .\tests\test_simplex.py
python .\tests\test_validation.py
python .\tests\test_two_phases.py
```

Pour exécuter tous les tests :

```powershell
Get-ChildItem .\tests -Filter "test_*.py" | ForEach-Object {
    python $_.FullName
}
```

Les tests couvrent notamment les contraintes ≤, ≥ et =, les problèmes irréalisables, les problèmes non bornés et les seconds membres négatifs.

## 9. Exemple de problème

Considérons le problème suivant :

Maximiser :

Z = 3X1 + 2X2

Sous les contraintes :

- X1 + X2 ≤ 4
- X1 ≤ 2
- X2 ≤ 3
- X1, X2 ≥ 0

La solution optimale attendue est :

- X1 = 2
- X2 = 2
- Z maximum = 10

## 10. Conclusion

Cette application constitue un outil pédagogique interactif permettant de comprendre et de mettre en pratique la programmation linéaire et la méthode du simplexe, depuis la formulation du problème jusqu'à l'interprétation de la solution.