import os 
a = int(input("entrer la valeur dde A :"))
b = int(input("entrer la valeur dde B :"))
c = int(input("entrer la valeur dde C :"))
d = int(input("entrer la valeur dde D:"))
e= max(a,c)
f = min(b,d)
if e <= f :
    print ([e,f])
else : 
    print("pas d' intersection")