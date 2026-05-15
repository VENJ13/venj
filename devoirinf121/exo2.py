import os 
chaine  = str(input("veuiller entrer votre caracteree :"))
for i in chaine:
    if i=="o" or i=="O":
        print("OK")
    elif i=="n" or i=="N":
        print("Desolé")
    else:
        print("Bizarre")
os.system("pause")            
        
             