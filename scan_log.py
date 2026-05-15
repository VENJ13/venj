import os
import wmi
import tkinter as tk
from tkinter import ttk, scrolledtext

def get_installed_software():
    """Récupère les informations des logiciels installés via WMI."""
    c = wmi.WMI()
    software_list = []
    
    # Liste les logiciels installés
    for product in c.Win32_Product():
        software_list.append({
            'Name': product.Name,
            'Version': product.Version,
            'Vendor': product.Vendor
        })
    
    return software_list

def show_software_info():
    """Affiche les informations des logiciels installés dans l'interface graphique."""
    software_list = get_installed_software()
    text_area.delete(1.0, tk.END)
    if software_list:
        for software in software_list:
            text_area.insert(tk.END, f"Nom: {software['Name']}\n")
            text_area.insert(tk.END, f"Version: {software['Version']}\n")
            text_area.insert(tk.END, f"Éditeur: {software['Vendor']}\n")
            text_area.insert(tk.END, "-"*40 + "\n")
    else:
        text_area.insert(tk.END, "Aucun logiciel détecté.\n")

# Création de l'interface graphique
root = tk.Tk()
root.configure(bg = "black")
root.title("Scan de Logiciels")

frame = ttk.Frame(root, padding="10")
frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

button = ttk.Button(frame, text="Scanner", command=show_software_info)
button.grid(row=0, column=0, padx=5, pady=5)

text_area = scrolledtext.ScrolledText(frame, width=60, height=20)
text_area.grid(row=1, column=0, padx=5, pady=5)

root.mainloop()
os.system("pause")