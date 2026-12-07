eleves_A = {"Mia", "Noah", "Liam", "Zoe"}
eleves_B = {"Zoe", "Emma", "Liam", "Olivier"}

groupe_A_seulement = eleves_A - eleves_B
difference_symetrique = eleves_A ^ eleves_B

print(groupe_A_seulement)
print(difference_symetrique)