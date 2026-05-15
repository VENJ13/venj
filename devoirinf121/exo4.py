import os 
car = str(input("entrer un caractere :"))
voy = "a,e,i,u,o,y"
for i in voy:
    print(i)
if car == i:
        print("c'est une voyelle que vous avez entré")
else:
        print("c'est une consonne que vous avez entré")     