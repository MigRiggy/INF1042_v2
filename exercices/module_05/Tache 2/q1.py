
try:
    age = int(input("Entrez votre âge : "))

except ValueError:
    print("Erreur : l'âge doit être un nombre entier.")

else:
    print(f"Vous avez {age} ans.")
