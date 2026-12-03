eleves = [
    {
        "nom": "Ava",
        "niveau": 12,
        "activites": ["programmation", "robotique", "mathématiques"]
    },
    {
        "nom": "Liam",
        "niveau": 11,
        "activites": ["robotique", "musique"]
    },
    {
        "nom": "Emma",
        "niveau": 12,
        "activites": ["programmation", "mathématiques"]
    },
    {
        "nom": "Noah",
        "niveau": 10,
        "activites": ["robotique", "programmation", "musique"]
    }
]

print("Noms des élèves :")

for eleve in eleves:
    print(eleve["nom"])

print("\nÉlèves de 12e année :")

for eleve in eleves:
    if eleve["niveau"] == 12:
        print(eleve["nom"])

activites_uniques = set()

for eleve in eleves:
    for activite in eleve["activites"]:
        activites_uniques.add(activite)

print("\nActivités uniques :", activites_uniques)

eleve_max = max(
    eleves,
    key=lambda eleve: len(eleve["activites"])
)

print(
    "Élève avec le plus d'activités :",
    eleve_max["nom"]
)

compteur = 0

for eleve in eleves:
    if "robotique" in eleve["activites"]:
        compteur += 1

print("Élèves en robotique :", compteur)