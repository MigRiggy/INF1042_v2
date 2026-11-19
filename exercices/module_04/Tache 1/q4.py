phrase = input("Entrez une phrase : ")

mots = phrase.split()

print("Liste de mots :", mots)
print("Nombre total de mots :", len(mots))

phrase_assemblee = "-".join(mots)

print("Phrase avec des tirets :", phrase_assemblee)