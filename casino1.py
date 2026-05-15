import tkinter
import random
import os

nom = input("Veuiller entrer votre nom complet : \n ")
print("bienvenue monsieur {} \n".format(nom))
prix = int(input("veuillez entrer vos gains :"))
print("monsieur {} vous vous installer avec {}Fcfa".format(nom,prix))

numero = int(input('entrez un chiffre entre 0 et 50 :'))
mise = int(input("entrer votre mise :"))
prix=prix - mise

gagne = random.randrange(50)
if numero == gagne:
        print("monsieur {}vous aves gagnez cette manche".format(nom))
        prix +=500
        print("vous avez desormait{}".format(prix))
else:
        print("desolé monsieur {} ce n' pas pour cette fois ".format(nom))
   
        prix -= 250
        print("monsieur {} il ne vous reste que {}".format(nom,prix)) 
        choix = input("voulez vous continuer la partie oui ou non ?")
        print("le numro gagnant est :", gagne)
