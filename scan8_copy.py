#import des bibliotheque 

import tkinter as tk
from tkinter import messagebox
import subprocess
import os
from tkinter import ttk, scrolledtext, messagebox

def get_antivirus_info():
    try:
        # Exécute la commande PowerShell pour obtenir les informations sur les antivirus
        result = subprocess.check_output(
            "powershell Get-CimInstance -Namespace root/securitycenter2 -ClassName AntiVirusProduct",
            shell=True, text=True
        )
        return result
    except subprocess.CalledProcessError as e:
        return f"Erreur lors de la récupération des informations sur l'antivirus : {e.output}"

def get_firewall_info():
    try:
        # Exécute la commande PowerShell pour obtenir les informations sur les pare-feu
        result = subprocess.check_output(
            "powershell Get-NetFirewallProfile",
            shell=True, text=True
        )
        return result
    except subprocess.CalledProcessError as e:
        return f"Erreur lors de la récupération des informations sur le pare-feu : {e.output}"

def analyze_system():
    # Récupère les informations sur les antivirus et les pare-feu
    antivirus_info = get_antivirus_info()
    firewall_info = get_firewall_info()
    
    # Affiche les résultats dans la zone de texte
    result_text.delete(1.0, tk.END)
    result_text.insert(tk.END, f"Antivirus Information:\n{antivirus_info}\n\nFirewall Information:\n{firewall_info}")


    
#creer une barre de chargement
   
def barre():

    from tqdm import tqdm
    import time
    for i in tqdm(range(100)):
        time.sleep(0.01)
    # Crée la fenêtre principale
root = tk.Tk()
root.title("ComputerScanSecurity")
root.configure(bg= "sky blue")
texte= tk.Label(root , text = "BIENVENUE DANS VOTRE OUTIL D'ANNALYSE", font = ("algerian" , 30), fg  = "white", bg = "sky blue")
texte.pack()
# Crée un bouton pour lancer l'analyse
analyze_button = tk.Button(root, text="Analyser", command=analyze_system, bg = "blue" , font = ("forte",12))
analyze_button.pack(pady=10)

# Crée une zone de texte pour afficher les résultats
result_text = scrolledtext.ScrolledText(root, height=20, width=100,font=("algerian"),fg="aqua" )
result_text.pack(padx=10, pady=10)
# Lance la boucle principale de l'interface graphique
root.resizable(width=False ,height=False)
label=tk.Button(root,text="quitter",command=quit, font = ("forte",12),bg="red")
label.pack()
root.mainloop()

os.system("pause")