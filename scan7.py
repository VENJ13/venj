import tkinter as tk
from tkinter import messagebox
import subprocess

# Fonction pour analyser l'état des antivirus et des pare-feu
def analyze_system():
    # Simule l'analyse des antivirus et des pare-feu
    try:
        # Remplacez ces commandes par les vraies commandes pour votre système
        antivirus_status = subprocess.check_output("echo Antivirus: OK", shell=True).decode().strip()
        firewall_status = subprocess.check_output("echo Firewall: Enabled", shell=True).decode().strip()
        
        result = f"Antivirus Status: {antivirus_status}\nFirewall Status: {firewall_status}"
    except subprocess.CalledProcessError as e:
        result = f"Erreur lors de l'analyse: {e.output.decode().strip()}"
    
    # Affiche le résultat dans la zone de texte
    result_text.delete(1.0, tk.END)
    result_text.insert(tk.END, result)

# Crée la fenêtre principale
root = tk.Tk()
root.title("Analyse des Antivirus et Pare-feu")

# Crée un bouton pour lancer l'analyse
analyze_button = tk.Button(root, text="Analyser le Système", command=analyze_system)
analyze_button.pack(pady=10)

# Crée une zone de texte pour afficher les résultats
result_text = tk.Text(root, height=10, width=50)
result_text.pack(padx=10, pady=10)

# Lance la boucle principale de l'interface graphique
root.mainloop()