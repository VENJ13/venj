
import winreg
import wmi
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import os

def get_installed_software():
    """Récupère les informations des logiciels installés via le registre Windows."""
    software_list = []
    try:
        reg_path = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, reg_path) as key:
            for i in range(0, winreg.QueryInfoKey(key)[0]):
                subkey_name = winreg.EnumKey(key, i)
                with winreg.OpenKey(key, subkey_name) as subkey:
                    try:
                        display_name = winreg.QueryValueEx(subkey, 'DisplayName')[0]
                        if any(keyword in display_name.lower() for keyword in ["antivirus", "antimalware", "firewall"]):
                            display_version = winreg.QueryValueEx(subkey, 'DisplayVersion')[0] if 'DisplayVersion' in winreg.QueryValueEx(subkey, '') else 'N/A'
                            publisher = winreg.QueryValueEx(subkey, 'Publisher')[0] if 'Publisher' in winreg.QueryValueEx(subkey, '') else 'N/A'
                            software_list.append({
                                'Name': display_name,
                                'Version': display_version,
                                'Publisher': publisher
                            })
                    except FileNotFoundError:
                        pass
    except Exception as e:
        software_list.append({'Error': str(e)})
    return software_list

def get_additional_software_info():
    """Utilise WMI pour obtenir des détails supplémentaires sur les logiciels installés."""
    c = wmi.WMI()
    additional_info_list = []
    for product in c.Win32_Product():
        if any(keyword in product.Name.casefold() for keyword in ["antivirus", "antimalware", "firewall"]):
            additional_info_list.append({
                'Name': product.Name,
                'Version': product.Version,
                'Vendor': product.Vendor
            })
    return additional_info_list

def generate_report(software_list, additional_info_list):
    """Génère un rapport des logiciels de sécurité installés."""
    report = []
    for software in software_list:
        report.append(f"Nom: {software['Name']}\n")
        report.append(f"Version: {software['Version']}\n")
        report.append(f"Éditeur: {software['Publisher']}\n")
        report.append("-" * 40 + "\n")
    
    report.append("Informations supplémentaires:\n")
    for info in additional_info_list:
        report.append(f"Nom: {info['Name']}\n")
        report.append(f"Version: {info['Version']}\n")
        report.append(f"Éditeur: {info['Vendor']}\n")
        report.append("-" * 40 + "\n")
    
    return ''.join(report)

def save_report_to_file(report):
    """Sauvegarde le rapport dans un fichier."""
    with open("security_software_report.txt", "w") as file:
        file.write(report)

def show_software_info():
    """Affiche les informations des logiciels de sécurité installés et génère un rapport."""
    software_list = get_installed_software()
    additional_info_list = get_additional_software_info()
    report = generate_report(software_list, additional_info_list)
    
    text_area.delete(1.0, tk.END)
    if software_list or additional_info_list:
        text_area.insert(tk.END, report)
        save_report_to_file(report)
        messagebox.showinfo("Rapport Généré", "Le rapport a été généré et sauvegardé dans 'security_software_report.txt'.")
    else:
        text_area.insert(tk.END, "Aucun logiciel de sécurité détecté.\n")

# Création de l'interface graphique
root = tk.Tk()
root.title("Scanner de Logiciels de Sécurité")

frame = ttk.Frame(root, padding="10")
frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

button = ttk.Button(frame, text="Scanner Logiciels de Sécurité", command=show_software_info)
button.grid(row=0, column=0, padx=5, pady=5)

text_area = scrolledtext.ScrolledText(frame, width=80, height=20, fg = "red")
text_area.grid(row=1, column=0, padx=5, pady=5)

root.mainloop()