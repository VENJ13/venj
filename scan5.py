import wmi
import tkinter as tk
from tkinter import ttk, scrolledtext

def get_additional_software_info():
    """Utilise WMI pour obtenir des détails supplémentaires sur les logiciels installés."""
    c = wmi.WMI()
    additional_info_list = []
    keywords = ["antivirus", "antimalware", "firewall"]

    for product in c.Win32_Product():
        if product.Name:  # Vérifie que product.Name n'est pas None
            if any(keyword in product.Name.casefold() for keyword in ["antivirus", "antimalware", "firewall"]):
                additional_info_list.append({
                    'Name': product.Name,
                    'Version': product.Version,
                    'Vendor': product.Vendor
                })

    return additional_info_list

def show_software_info():
    """Affiche les informations des logiciels de sécurité installés dans l'interface graphique."""
    additional_info_list = get_additional_software_info()
    text_area.delete(1.0, tk.END)
    if additional_info_list:
        for info in additional_info_list:
            text_area.insert(tk.END, f"Nom: {info['Name']}\n")
            text_area.insert(tk.END, f"Version: {info['Version']}\n")
            text_area.insert(tk.END, f"Éditeur: {info['Vendor']}\n")
            text_area.insert(tk.END, "-"*40 + "\n")
    else:
        text_area.insert(tk.END, "Aucun logiciel de sécurité détecté.\n")

# Création de l'interface graphique
root = tk.Tk()
root.title("Scanner de Logiciels de Sécurité")

frame = ttk.Frame(root, padding="10")
frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

button = ttk.Button(frame, text="Scanner Logiciels de Sécurité", command=show_software_info)
button.grid(row=0, column=0, padx=5, pady=5)

text_area = scrolledtext.ScrolledText(frame, width=80, height=20)
text_area.grid(row=1, column=0, padx=5, pady=5)

root.mainloop()