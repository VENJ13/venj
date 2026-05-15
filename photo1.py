import os
import tkinter
root =tkinter.Tk()
#charger l image
photo = tkinter.PhotoImage(file="C:\Users\VENJ\Documents\venj\image\css.jpg")

lab= tkinter.Label(root,image=photo)
lab.image = photo
lab.pack(fill ="both",expand=True)
bout =tkinter.Button(root , text="Cliquer moi")
bout.pack()
root.mainloop
os.system('pause')