
matchs = (
    ("Tigres", "Lynx", 25, 18),
    ("Aigles", "Panthères", 22, 25),
    ("Tigres", "Panthères", 25, 23),
    ("Lynx", "Aigles", 19, 25),
    ("Tigres", "Aigles", 21, 25),
    ("Lynx", "Panthères", 25, 20)
)

victoires = {
    "Tigres": 0,
    "Lynx": 0,
    "Aigles": 0,
    "Panthères": 0
}

defaites = {
    "Tigres": 0,
    "Lynx": 0,
    "Aigles": 0,
    "Panthères": 0
}

points = {
    "Tigres": 0,
    "Lynx": 0,
    "Aigles": 0,
    "Panthères": 0
}

for match in matchs:
    equipe1, equipe2, score1, score2 = match

    points[equipe1] += score1
    points[equipe2] += score2

    if score1 > score2:
        print(equipe1, "ont battu", equipe2, "par", score1, "à", score2)
        victoires[equipe1] += 1
        defaites[equipe2] += 1
    else:
        print(equipe2, "ont battu", equipe1, "par", score2, "à", score1)
        victoires[equipe2] += 1
        defaites[equipe1] += 1

print("\nVICTOIRES")

for equipe in victoires:
    print(equipe, ":", victoires[equipe], "victoires")

meilleure_equipe = max(victoires, key=victoires.get)

print("\nL'équipe avec le plus de victoires est :", meilleure_equipe)

print("\nPOINTS TOTAUX")

for equipe in points:
    print(equipe, ":", points[equipe], "points")

meilleurs_points = max(points, key=points.get)

print("\nL'équipe avec le plus de points est :", meilleurs_points)

print("\nBILAN DES ÉQUIPES")

for equipe in victoires:
    if victoires[equipe] > defaites[equipe]:
        print(equipe, "a terminé avec plus de victoires que de défaites.")
    elif victoires[equipe] == defaites[equipe]:
        print(equipe, "a terminé avec autant de victoires que de défaites.")
    else:
        print(equipe, "a terminé avec plus de défaites que de victoires.")
