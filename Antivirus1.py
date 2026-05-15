
import tkinter as tk
from tkinter import filedialog, messagebox
import os
import hashlib
import threading

# Fonction pour scanner les fichiers
def scan_files():
    # Récupérer le chemin du fichier à scanner
    file_path = entry_file_path.get()
    
    # Vérifier si le fichier existe
    if not os.path.exists(file_path):
        messagebox.showerror("Erreur", "Le fichier n'existe pas")
        return
    
    # Récupérer le contenu du fichier
    with open(file_path, 'rb') as file:
        file_content = file.read()
    
    # Calculer l'empreinte MD5 du fichier
    md5_hash = hashlib.md5(file_content).hexdigest()
    
    # Vérifier si le fichier est infecté
    if md5_hash in virus_database:
        messagebox.showwarning("Virus détecté", "Le fichier est infecté")
    else:
        messagebox.showinfo("Fichier sécurisé", "Le fichier n'est pas infecté")

# Fonction pour mettre à jour la base de données des virus
def update_virus_database():
    # Télécharger la mise à jour de la base de données des virus
    # (cette partie est à implémenter)
    pass

# Fonction pour créer l'interface graphique
def create_gui():
    global entry_file_path
    
    # Créer la fenêtre principale
    root = tk.Tk()
    root.title("Antivirus")
    
    # Créer le label et l'entrée pour le chemin du fichier
    label_file_path = tk.Label(root, text="Chemin du fichier à scanner :")
    label_file_path.pack()
    entry_file_path = tk.Entry(root, width=50)
    entry_file_path.pack()
    
    # Créer le bouton pour scanner le fichier
    button_scan = tk.Button(root, text="Scanner", command=scan_files)
    button_scan.pack()
    
    # Créer le bouton pour mettre à jour la base de données des virus
    button_update = tk.Button(root, text="Mettre à jour la base de données des virus", command=update_virus_database)
    button_update.pack()
    
    # Lancer la fenêtre principale
    root.mainloop()

# Base de données des virus (à compléter)
virus_database = {
    "md5_hash_virus1": "virus1",
    "md5_hash_virus2": "virus2",
    # ...
}

# Lancer l'interface graphique
create_gui()