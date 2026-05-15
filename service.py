import tkinter
import os
import wmi
def service(*args):
    

    import wmi

    # Créez une instance de WMI
    c = wmi.WMI()

    # Obtenez la liste des services
    for service in c.Win32_Service():
        print( f"Nom du service : {service.Name}")
        print( f"Statut : {service.State}")
        print( f"Description : {service.Description}")
        print( "-" * 30)
    l.config(text= f"vos services sont :  {service}")   
f = tkinter.Tk()
l = tkinter.Label(f , text = "service :" , font =("arial", 10))
l.pack()

b = tkinter.Button(f, text = "BOUTON" , command = service)
b.pack()
f.mainloop()
os.system("pause")
