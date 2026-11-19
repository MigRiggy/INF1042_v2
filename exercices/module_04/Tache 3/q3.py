
import random

A = set(random.sample(range(1, 21), 10))
B = set(random.sample(range(1, 21), 10))

print("Set A :", A)
print("Set B :", B)

print("Union :", A | B)
print("Intersection :", A & B)
print("Différence :", A - B)
