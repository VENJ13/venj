import os
import math
n = int(input("entrez un nombre :"))
s = 0
i = 0
if n>=5:
    while i<n and i>5:
        s = i**3
        s+=s
        print(s)
        i+=1