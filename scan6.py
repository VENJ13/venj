import tkinter 
from tkinter import messagebox
from tkinter import ttk, scrolledtext, messagebox

def annule(*args):
    messagebox.askquestion("avertissement" , "desirez vous vraiment quitter ce programme")
def autre():
    
    
    import os
    import tkinter as tk
    from tkinter import ttk, scrolledtext
    import winreg

    def get_installed_antivirus():
        """Récupère les informations des logiciels antivirus installés via le registre Windows."""
        antivirus_list = []
        try:
            # Chemin du registre pour les logiciels installés
            reg_path = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, reg_path) as key:
                for i in range(0, winreg.QueryInfoKey(key)[0]):
                    subkey_name = winreg.EnumKey(key, i)
                    with winreg.OpenKey(key, subkey_name) as subkey:
                        try:
                            display_name = winreg.QueryValueEx(subkey, 'DisplayName')[0]
                            display_version = winreg.QueryValueEx(subkey, 'DisplayVersion')[0]
                            publisher = winreg.QueryValueEx(subkey, 'Publisher')[0]
                            if 'antivirus' in display_name.casefold():
                                antivirus_list.append({
                                    'Name': display_name,
                                    'Version': display_version,
                                    'Publisher': publisher
                                })
                        except FileNotFoundError:
                            pass
        except Exception as e:
            antivirus_list.append({'Error': str(e)})
        return antivirus_list

    def show_antivirus_info():
        """Affiche les informations des antivirus installés dans l'interface graphique."""
        antivirus_list = get_installed_antivirus()
        text_area.delete(1.0, tk.END)
        if antivirus_list:
            for av in antivirus_list:
                if 'Error' in av:
                    text_area.insert(tk.END, f"Erreur: {av['Error']}\n")
                else:
                    text_area.insert(tk.END, f"Nom: {av['Name']}\n")
                    text_area.insert(tk.END, f"Version: {av['Version']}\n")
                    text_area.insert(tk.END, f"Publisher: {av['Publisher']}\n")
                    text_area.insert(tk.END, "-"*40 + "\n")
        else:
            text_area.insert(tk.END, "Aucun antivirus détecté.\n")

    # Création de l'interface graphique
    root = tkinter.Toplevel(fen2)
    root.title("ComputerScanSecurity")
    root.configure(bg = "black")
    frame = ttk.Frame(root, padding="10")
    frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

    button = ttk.Button(root, text="Scanner Antivirus", command=show_antivirus_info)
    button.grid(row=0, column=0, padx=5, pady=5)

    text_area = scrolledtext.ScrolledText(root, width=60, height=20 , fg = "red"  ,bg = "black")
    text_area.grid(row=1, column=0, padx=5, pady=5)
    root.mainloop()
    os.system("pause")
    
    
fen2 = tkinter.Tk()
fen2.configure(bg = "black")
fen2.title("ComputerScanSecurity")

texte = tkinter.Label(fen2 , text = "BIENVENUE DANS VOTRE OUTIL D'ANNALYSE" , font = ("italie" , 30) , fg = "red")
texte.pack()
bouton1 = tkinter.Button(fen2 , text= "ANNALYSER" , bg= "blue",width = 10  , height =2 , command = autre)
bouton1.pack(padx=500 , pady=50)
bouton2 = tkinter.Button(fen2 , text= "annuler", bg = "yellow" , command = annule ,)
bouton2.pack(padx = 500 , pady = 100)
menue2 = tkinter.Menu(fen2)
men1 = tkinter.Menu(menue2)
men1.add_command(label = "ouvrir")

men1.add_command(label = "liste")
men1.add_command(label = "tache")
men1.add_command(label = "execution")
men1.add_command(label = "parcourir")
men1.add_command(label = "fermer")
menue2.add_cascade(label ="ouvrir" , menu = men1)
fen2.config(menu = menue2)



fen2.mainloop()