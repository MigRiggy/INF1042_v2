
def remplacer_ponctuation(texte):
    ponctuation = [",", ".", "!", "?", ";", ":", "'", "’", '"', "(", ")", "-"]

    for caractere in ponctuation:
        texte = texte.replace(caractere, " ")

    return texte


paragraphe = """Colle ici le paragraphe donné dans la consigne."""

# Enlever la ponctuation
paragraphe = remplacer_ponctuation(paragraphe)

# Ignorer les majuscules
mots = paragraphe.lower().split()

# Créer le dictionnaire
compteur = {}

for mot in mots:
    if mot in compteur:
        compteur[mot] += 1
    else:
        compteur[mot] = 1

print(compteur)
