import os 
a = int(input("enter uen année :"))
if a%4==0 and a%100 != 0 and a%400 != 0 : 
    print("c' est une année bissextile")
else:
    print("ce  n'est une année bissextile")