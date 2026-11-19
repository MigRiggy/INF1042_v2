
import random

nombres = [random.randint(1, 20) for i in range(100)]

print("Liste originale :", nombres)

nombres_uniques = set(nombres)

liste_triee = sorted(nombres_uniques)

print("Liste sans doublons et triée :", liste_triee)
