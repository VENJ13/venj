import os 
import math
a=int(input("enter la valeur de a :"))
b=int(input("enter la valeur de b :"))
c=int(input("enter la valeur de c :"))
print("votre equation est :",a,"x2 +",b,"x +",c)
rad = b**2 - (4*a*c)
if rad<0:
    print(" ATTENTION!!! votre equation n'est pas du 2nd degres!!!")
elif rad==0:
    s= -b/(2*a)
    print("la solutoin dans R est :" ,s)
else:
    
    rad1 = rad**(1/2)
    s11 = (-b)/(2*a)
    s12 = (-rad1) /(2*a)
    s1 = s11+s12
    s22 = (-b)/(2*a)
    s221= rad1 /(2*a)
    s2 = s22+s221
    print("les solutions dans R sont  : ","(",s1 ,";", s2,")")

    
