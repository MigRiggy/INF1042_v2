try:
    with open("valeurs.txt", "r") as file:
        with open("bas.txt", "w") as bas:
            with open("haut.txt", "w") as haut:

                for ligne in file:
                    valeur = int(ligne.strip())

                    if valeur < 50000:
                        bas.write(str(valeur) + "\n")
                    else:
                        haut.write(str(valeur) + "\n")

except FileNotFoundError:
    print("Le fichier n'existe pas.")