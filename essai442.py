import tkinter as tk
from tkinter import messagebox, ttk
import time

# Interface graphique de l'application
class NetworkSecurityApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sécurité Réseau")
        self.root.geometry("800x600")

        # Liste des appareils connectés avec détails
        self.devices = []

        # Cadre principal
        self.main_frame = tk.Frame(self.root)
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        # Boutons
        tk.Button(self.main_frame, text="Scanner Réseau", command=self.scan_network).pack(pady=10)
        tk.Button(self.main_frame, text="Ajouter un Appareil", command=self.add_device).pack(pady=10)
        tk.Button(self.main_frame, text="Supprimer un Appareil", command=self.remove_device).pack(pady=10)
        tk.Button(self.main_frame, text="Bloquer un Service", command=self.block_service).pack(pady=10)

        # Tableau des appareils
        self.devices_table = ttk.Treeview(self.main_frame, columns=("Nom", "IP", "Durée", "Services"), show='headings')
        self.devices_table.heading("Nom", text="Nom")
        self.devices_table.heading("IP", text="IP")
        self.devices_table.heading("Durée", text="Temps sur Réseau")
        self.devices_table.heading("Services", text="Services Utilisés")
        self.devices_table.pack(fill=tk.BOTH, expand=True)

    def scan_network(self):
        # Simule la découverte des appareils sur le réseau avec des détails supplémentaires
        current_time = time.strftime("%H:%M:%S", time.localtime())
        self.devices = [
            ("Appareil1", "192.168.1.2", current_time, "HTTP, FTP"),
            ("Appareil2", "192.168.1.3", current_time, "SSH, HTTPS")
        ]
        self.update_table()

    def add_device(self):
        # Ajouter un appareil au réseau (exemple)
        messagebox.showinfo("Ajouter Appareil", "Fonctionnalité à implémenter.")
        
    def remove_device(self):
        # Supprimer un appareil du réseau (exemple)
        messagebox.showinfo("Supprimer Appareil", "Fonctionnalité à implémenter.")

    def block_service(self):
        # Bloquer un service spécifique (exemple)
        messagebox.showinfo("Bloquer Service", "Fonctionnalité à implémenter.")
        
    def update_table(self):
        # Met à jour le tableau des appareils
        for row in self.devices_table.get_children():
            self.devices_table.delete(row)
        for device in self.devices:
            self.devices_table.insert("", "end", values=device)

# Lancer l'application
if __name__ == "__main__":
    root = tk.Tk()
    app = NetworkSecurityApp(root)
    root.mainloop()
