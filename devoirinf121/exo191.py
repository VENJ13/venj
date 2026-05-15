import os
import math
n = 10 # hauteur du triangle

for i in range(1, n+1):
    print("*" * i)
n = 5

for i in range(1, n + 1):
    print(" " * (n - i) + "*" * (2 * i - 1))
