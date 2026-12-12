
try:
    note1 = float(input("Entrez la première note : "))
    note2 = float(input("Entrez la deuxième note : "))

    if note1 < 0 or note1 > 100 or note2 < 0 or note2 > 100:
        raise ValueError("Erreur : la note doit être entre 0 et 100.")

except ValueError as erreur:
    print(erreur)

else:
    moyenne = (note1 + note2) / 2
    print(f"Votre moyenne est de {moyenne}.")

finally:
    print("Fin du programme.")
