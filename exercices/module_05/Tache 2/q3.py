
solde = 250.00

try:
    montant = float(input("Entrez le montant du retrait : "))

    if montant <= 0:
        raise ValueError("Erreur : le montant doit être positif.")

    if montant > solde:
        raise ValueError("Erreur : fonds insuffisants.")

except ValueError as erreur:
    print(erreur)

else:
    solde = solde - montant
    print(f"Nouveau solde : {solde:.2f} $")

finally:
    print("Fin de la transaction.")
