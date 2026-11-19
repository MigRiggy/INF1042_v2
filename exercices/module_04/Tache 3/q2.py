
import math

def distance(point):
    x, y = point
    return math.sqrt(x**2 + y**2)

point = (3, 4)

print("Distance :", distance(point))
