notes = [12, 15, 9, 18, 15, 12]

moyenne = sum(notes) / len(notes)
print("Moyenne :", moyenne)

frequence_max = 0
plus_frequent = notes[0]

for note in notes:
    frequence = notes.count(note)

    if frequence > frequence_max:
        frequence_max = frequence
        plus_frequent = note

print("Valeur la plus fréquente :", plus_frequent)