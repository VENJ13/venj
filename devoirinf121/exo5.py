import os 
s = int(input("entre le nombre de secondes correspondantes :"))
m = s//60
h = s//3600
ss = s - h*3600
mm=ss//60
sss=ss-mm*60
print("le temps est  :",h,"heures:",mm,"minutes :",sss,"secondes")
