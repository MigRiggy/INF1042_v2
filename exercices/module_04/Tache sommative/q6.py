achats = [
    ("Liam", "Galaxy Battle", "PC", 59.99),
    ("Emma", "Speed Zone", "PlayStation", 49.99),
    ("Liam", "Pixel Quest", "Switch", 39.99),
    ("Noah", "Galaxy Battle", "PC", 59.99),
    ("Emma", "Sky Builder", "PC", 29.99),
    ("Olivia", "Speed Zone", "Xbox", 54.99),
    ("Liam", "Sky Builder", "PC", 29.99),
    ("Noah", "Pixel Quest", "Switch", 39.99)
]

print("Tous les achats :")

for achat in achats:
    nom, jeu, plateforme, prix = achat

    print(
        f"{nom} a acheté {jeu} sur {plateforme} "
        f"pour {prix} $."
    )

jeux_uniques = set()

plateformes_uniques = set()

depenses_clients = {}

nombre_achats_jeux = {}

total_depense = 0

for achat in achats:
    nom, jeu, plateforme, prix = achat

    jeux_uniques.add(jeu)
    plateformes_uniques.add(plateforme)

    total_depense += prix

    if nom in depenses_clients:
        depenses_clients[nom] += prix
    else:
        depenses_clients[nom] = prix

    if jeu in nombre_achats_jeux:
        nombre_achats_jeux[jeu] += 1
    else:
        nombre_achats_jeux[jeu] = 1

print("\nTotal dépensé :", round(total_depense, 2), "$")

print("\nDépenses par client :")

for client, montant in depenses_clients.items():
    print(client, ":", round(montant, 2), "$")

client_max = max(depenses_clients, key=depenses_clients.get)

print(
    "\nClient ayant dépensé le plus :",
    client_max,
    "avec",
    round(depenses_clients[client_max], 2),
    "$"
)

print("\nNombre d'achats par jeu :")

for jeu, quantite in nombre_achats_jeux.items():
    print(jeu, ":", quantite)

print("\nAchats effectués sur PC :")

for achat in achats:
    if achat[2] == "PC":
        print(achat)

jeu_max = max(nombre_achats_jeux, key=nombre_achats_jeux.get)

print("\n===== RÉSUMÉ FINAL =====")

print("Nombre total d'achats :", len(achats))
print("Jeux uniques :", jeux_uniques)
print("Plateformes uniques :", plateformes_uniques)
print("Client ayant dépensé le plus :", client_max)
print("Jeu le plus acheté :", jeu_max)