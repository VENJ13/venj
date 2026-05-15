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
root = tk.Tk()
root.title("ComputerScanSecurity")
root.configure(bg = "black")
frame = ttk.Frame(root, padding="10")
frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
text= ttk.Label(frame , text = "BIENVENUE DANS VOTRE OUTIL D' ANNALYSE" , font = ("arial" , 20))
text.grid( row=10, padx  = 0 , pady = 20)
button = ttk.Button(frame, text="Scanner Antivirus", command=show_antivirus_info)
button.grid(row=0, column=0, padx=5, pady=5)

text_area = scrolledtext.ScrolledText(frame, width=60, height=20 , fg = "red")
text_area.grid(row=1, column=0, padx=5, pady=5)
root.mainloop()
os.system("pause")