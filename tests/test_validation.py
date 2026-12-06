
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.core.validation import valider_probleme


def tester(nom, erreurs_attendues, erreurs_obtenues):
    if erreurs_attendues and not erreurs_obtenues:
        raise AssertionError(f"{nom} : une erreur était attendue.")

    if not erreurs_attendues and erreurs_obtenues:
        raise AssertionError(
            f"{nom} : erreurs inattendues : {erreurs_obtenues}"
        )

    print(f"OK - {nom}")


# Test 1 : problème classique valide
erreurs = valider_probleme(
    [3, 2],
    [[1, 1], [1, 0], [0, 1]],
    [4, 2, 3]
)
tester("Problème classique valide", False, erreurs)


# Test 2 : contraintes >= et =
erreurs = valider_probleme(
    [3, 2],
    [[1, 1], [1, 0], [0, 1]],
    [4, 2, 3],
    relations=[">=", "<=", "="]
)
tester("Relations <=, >= et =", False, erreurs)


# Test 3 : second membre négatif accepté
erreurs = valider_probleme(
    [1],
    [[-1]],
    [-2],
    relations=["<="]
)
tester("Second membre négatif accepté", False, erreurs)


# Test 4 : nombre de relations incorrect
erreurs = valider_probleme(
    [3, 2],
    [[1, 1], [1, 0]],
    [4, 2],
    relations=["<="]
)
tester("Nombre de relations incorrect", True, erreurs)


# Test 5 : relation invalide
erreurs = valider_probleme(
    [3, 2],
    [[1, 1]],
    [4],
    relations=["<"]
)
tester("Relation invalide", True, erreurs)


# Test 6 : dimensions incompatibles
erreurs = valider_probleme(
    [3, 2],
    [[1, 1, 2]],
    [4]
)
tester("Dimensions incompatibles", True, erreurs)


# Test 7 : coefficient infini
erreurs = valider_probleme(
    [3, float("inf")],
    [[1, 1]],
    [4]
)
tester("Coefficient non fini", True, erreurs)


# Test 8 : problème sans variable
erreurs = valider_probleme(
    [],
    [[]],
    [4]
)
tester("Absence de variables", True, erreurs)


print("\nTous les tests de validation sont réussis !")
