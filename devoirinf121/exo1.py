import os 
a = int(input("entrer la la valeur du 1er nombre:"))
b = int(input("entrer la la valeur du 2e nombre:"))
c = int(input("entrer la la valeur du 3e nombre:"))
l = [a,b,c,5,15]
if len(l)%2==0 :
    d = l[2]/2
    r= d-1
    t = d+1
    s = (r+t)/2
    print("l'element median est :" , s)
else:
    print("l'element median est :",l[1:]/2)    
