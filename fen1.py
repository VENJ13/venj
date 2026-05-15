import os
import tkinter
#creation et configuration de la fenetre principale 
root = tkinter.Tk()
root.title("computerscansecurity")
root.configure(bg = "gray")
#creeer un 1er bouton
bout=tkinter.Button(root,text = "appuyer",bg ="skyblue")
bout.place(anchor="sw",x=505, y=80)
#creer un 1er label
label  =tkinter.Label(root , text="QUE SOUHAITEZ VOUS FAIRE ? ", font=("Tw cen MT (corps)",50),fg = "red", bg="gray")
label.place(anchor="nw", x=25,y=25)
#creation dd' un trait de separation
sep = tkinter.Frame(root,height = 700 , width =10,bg="yellow")
sep.place( x = 750, y =0)
#creation d un 2eme labbel
lab1 =tkinter.Label(root, text="cliquer ici pour connaitre le statut de votre protection",font=("itali",15),fg = "skyblue")
lab1.place(anchor="sw",x=300 , y=750)
#creation d un 2 eme bouton
b1 =tkinter.Button(root , text="verifier") 
b1.place( anchor="sw",x=500, y=800)
#lancer la fenetre principale
root.mainloop()
os.system("pause")
