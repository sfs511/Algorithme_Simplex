
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.core.simplex import simplex


def verifier(nom, resultat, statut_attendu, objectif_attendu=None):
    statut = resultat["status"]

    if statut != statut_attendu:
        raise AssertionError(
            f"{nom} : statut attendu {statut_attendu}, obtenu {statut}. "
            f"{resultat.get('message', '')}"
        )

    if objectif_attendu is not None:
        objectif = resultat["objectif"]

        if abs(objectif - objectif_attendu) > 1e-6:
            raise AssertionError(
                f"{nom} : objectif attendu {objectif_attendu}, obtenu {objectif}."
            )

    print(f"OK - {nom}")


# Test 1 : contraintes <=
r1 = simplex(
    c=[3, 2],
    A=[
        [1, 1],
        [1, 0],
        [0, 1]
    ],
    b=[4, 2, 3]
)
verifier("Contraintes <=", r1, "optimal", 10)


# Test 2 : contraintes >= et <=
r2 = simplex(
    c=[3, 2],
    A=[
        [1, 1],
        [1, 0],
        [0, 1]
    ],
    b=[2, 4, 3],
    relations=[">=", "<=", "<="]
)
verifier("Contraintes >=", r2, "optimal", 18)


# Test 3 : contrainte d'égalité
r3 = simplex(
    c=[3, 2],
    A=[
        [1, 1],
        [1, 0],
        [0, 1]
    ],
    b=[4, 3, 3],
    relations=["=", "<=", "<="]
)
verifier("Contrainte =", r3, "optimal", 11)


# Test 4 : problème irréalisable
r4 = simplex(
    c=[1],
    A=[
        [1],
        [1]
    ],
    b=[3, 2],
    relations=[">=", "<="]
)
verifier("Problème irréalisable", r4, "infeasible")


# Test 5 : problème non borné
r5 = simplex(
    c=[1, 1],
    A=[
        [1, -1]
    ],
    b=[1],
    relations=[">="]
)
verifier("Problème non borné", r5, "unbounded")


# Test 6 : second membre négatif
r6 = simplex(
    c=[1],
    A=[
        [-1],
        [1]
    ],
    b=[-2, 5],
    relations=["<=", "<="]
)
verifier("Second membre négatif", r6, "optimal", 5)


print("\nTous les tests du simplexe en deux phases sont réussis !")
