
import sys
from pathlib import Path

# Ajouter le dossier principal du projet au chemin Python
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.core.simplex import simplex


def test_simplex():
    # Max Z = 3x + 2y
    #
    # x + y <= 4
    # x <= 2
    # y <= 3
    # x, y >= 0

    c = [3, 2]

    A = [
        [1, 1],
        [1, 0],
        [0, 1]
    ]

    b = [4, 2, 3]

    resultat = simplex(c, A, b)

    assert resultat["status"] == "optimal"
    assert abs(resultat["solution"][0] - 2) < 1e-6
    assert abs(resultat["solution"][1] - 2) < 1e-6
    assert abs(resultat["objectif"] - 10) < 1e-6

    print("Tous les tests sont réussis !")
    print("Solution :", resultat["solution"])
    print("Bénéfice maximal :", resultat["objectif"])


if __name__ == "__main__":
    test_simplex()



from src.core.validation import valider_probleme

# Test de validation d'un problème correct
c_test = [3, 2]
A_test = [
    [1, 1],
    [1, 0],
    [0, 1]
]
b_test = [4, 2, 3]

erreurs = valider_probleme(c_test, A_test, b_test)

assert erreurs == [], f"Erreur inattendue : {erreurs}"

# Test d'un problème avec une ressource négative
erreurs = valider_probleme(
    [3, 2],
    [[1, 1]],
    [-4]
)

# Vérification : un second membre négatif est accepté
erreurs = valider_probleme(
    [1],
    [[-1]],
    [-2],
    relations=["<="]
)

assert len(erreurs) == 0, (
    f"Un second membre négatif aurait dû être accepté : {erreurs}"
)

print("OK - Second membre négatif accepté")

print("Tous les tests de validation sont réussis !")

