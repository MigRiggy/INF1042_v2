liste_a = [
    "Batterie", "Basse", "Piano",
    "Basse", "Guitare", "Batterie"
]

liste_b = [
    "Piano", "Voix", "Guitare",
    "Synthé", "Piano"
]
ensemble_a = set(liste_a)
ensemble_b = set(liste_b)

print("Liste A :", ensemble_a)
print("Liste B :", ensemble_b)

communs = ensemble_a & ensemble_b
print("Instruments communs :", communs)

differents = ensemble_a ^ ensemble_b
print("Instruments différents :", differents)

tous_instruments = ensemble_a | ensemble_b
print("Tous les instruments :", tous_instruments)