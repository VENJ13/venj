
import tkinter as tk
from tkinter import filedialog, messagebox
import os
import hashlib
import threading
import sqlite3

# Création de la base de données des virus
conn = sqlite3.connect('virus_database.db')
cursor = conn.cursor()

# Création de la table des virus
cursor.execute('''
    CREATE TABLE IF NOT EXISTS virus (
        id INTEGER PRIMARY KEY,
        md5_hash TEXT,
        nom_virus TEXT
    )
''')

# Fonction pour ajouter un virus à la base de données
def add_virus(md5_hash, nom_virus):
    cursor.execute('INSERT INTO virus (md5_hash, nom_virus) VALUES (?, ?)', (md5_hash, nom_virus))
    conn.commit()

# Fonction pour supprimer un virus de la base de données
def delete_virus(id):
    cursor.execute('DELETE FROM virus WHERE id = ?', (id,))
    conn.commit()

# Fonction pour récupérer la liste des virus de la base de données
def get_virus_list():
    cursor.execute('SELECT * FROM virus')
    return cursor.fetchall()

# Fonction pour scanner un fichier
def scan_file():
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
    cursor.execute('SELECT * FROM virus WHERE md5_hash = ?', (md5_hash,))
    virus = cursor.fetchone()
    
    if virus:
        messagebox.showwarning("Virus détecté", "Le fichier est infecté par le virus {}".format(virus[2]))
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
    button_scan = tk.Button(root, text="Scanner", command=scan_file)
    button_scan.pack()
    
    # Créer le bouton pour mettre à jour la base de données des virus
    button_update = tk.Button(root, text="Mettre à jour la base de données des virus", command=update_virus_database)
    button_update.pack()
    
    # Créer le bouton pour ajouter un virus à la base de données
    button_add_virus = tk.Button(root, text="Ajouter un virus à la base de données", command=lambda: add_virus_window())
    button_add_virus.pack()
    
    # Créer le bouton pour supprimer un virus de la base de données
    button_delete_virus = tk.Button(root, text="Supprimer un virus de la base de données", command=lambda: delete_virus_window())
    button_delete_virus.pack()
    
    # Lancer la fenêtre principale
    root.mainloop()

# Fonction pour créer la fenêtre d'ajout de virus
def add_virus_window():
    # Créer la fenêtre d'ajout de virus
    add_virus_root = tk.Tk()
    add_virus_root.title("Ajouter un virus à la base de données")
    
    # Créer le label et l'entrée pour le MD5 du virus
    label_md5_hash = tk.Label(add_virus_root, text="MD5 du virus :")
    label_md5_hash.pack()
    entry_md5_hash = tk.Entry(add_virus_root, width=50)
    entry_md5_hash.pack()
    
    # Créer le label et l'entrée pour le nom du virus
    
