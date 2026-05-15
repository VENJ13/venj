import os
import tkinter as tk

from tkinter import messagebox, ttk, simpledialog



import subprocess  # Pour exécuter des commandes système

def list_services(self):
    # Lister les services et applications en cours d'exécution
    services_window = tk.Toplevel(self.root)
    services_window.title("Services et Applications")
    services_window.geometry("800x400")

    services_table = ttk.Treeview(services_window, columns=("Nom", "PID", "Mémoire"), show='headings', height=20)
    services_table.heading("Nom", text="Nom")
    services_table.heading("PID", text="PID")
    services_table.heading("Mémoire", text="Mémoire (Ko)")
    services_table.column("Nom", width=400)
    services_table.column("PID", width=100)
    services_table.column("Mémoire", width=150)
    services_table.pack(fill=tk.BOTH, expand=True)

    # Exécuter la commande `tasklist` pour récupérer les processus
    try:
        result = subprocess.run(["tasklist"], capture_output=True, text=True, check=True)
        lines = result.stdout.splitlines()

        # Traiter les lignes pour extraire les informations des processus
        for line in lines[3:]:  # Ignorer les 3 premières lignes d'en-tête
            parts = line.split()
            if len(parts) >= 5:
                name = parts[0]
                pid = parts[1]
                memory = parts[-2]  # La mémoire utilisée est généralement dans l'avant-dernier champ
                services_table.insert("", "end", values=(name, pid, memory))
    except Exception as e:
        messagebox.showerror("Erreur", f"Impossible de récupérer les services : {e}")



    # Exécuter la commande `tasklist` pour récupérer les processus
    try:
        result = subprocess.run(["tasklist"], capture_output=True, text=True, check=True)
        lines = result.stdout.splitlines()

        # Traiter les lignes pour extraire les informations des processus
        for line in lines[3:]:  # Ignorer les 3 premières lignes d'en-tête
            parts = line.split()
            if len(parts) >= 5:
                name = parts[0]
                pid = parts[1]
                memory = parts[-2]  # La mémoire utilisée est généralement dans l'avant-dernier champ
                services_table.insert("", "end", values=(name, pid, memory))
    except Exception as e:
        messagebox.showerror("Erreur", f"Impossible de récupérer les services : {e}")

# Interface graphique de l'application
class NetworkSecurityApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sécurité Réseau")
        self.root.geometry("800x500")

        # Liste des appareils connectés
        self.devices = []

        # Style ttk
        self.style = ttk.Style()
        self.style.configure("TButton", font=("Arial", 12))
        self.style.configure("Treeview.Heading", font=("Arial", 12, "bold"))

        # Menu
        self.menu_bar = tk.Menu(self.root)
        self.root.config(menu=self.menu_bar)

        self.file_menu = tk.Menu(self.menu_bar, tearoff=0)
        self.file_menu.add_command(label="Quitter", command=self.root.quit)
        self.menu_bar.add_cascade(label="Fichier", menu=self.file_menu)

        self.help_menu = tk.Menu(self.menu_bar, tearoff=0)
        self.help_menu.add_command(label="À propos", command=self.show_about)
        self.menu_bar.add_cascade(label="Aide", menu=self.help_menu)

        # Cadre principal
        self.main_frame = tk.Frame(self.root)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Boutons
        button_frame = tk.Frame(self.main_frame)
        button_frame.pack(fill=tk.X, pady=10)

        ttk.Button(button_frame, text="Scanner Réseau", command=self.scan_network).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Ajouter un Appareil", command=self.add_device).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Supprimer un Appareil", command=self.remove_device).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Bloquer un Service", command=self.block_service).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Lister Services et Applications", command=self.list_services).pack(side=tk.LEFT, padx=5)

        # Tableau des appareils
        self.devices_table = ttk.Treeview(self.main_frame, columns=("Nom", "IP"), show='headings', height=15)
        self.devices_table.heading("Nom", text="Nom")
        self.devices_table.heading("IP", text="IP")
        self.devices_table.column("Nom", width=200)
        self.devices_table.column("IP", width=200)
        self.devices_table.pack(fill=tk.BOTH, expand=True)

    def scan_network(self):
        # Simule la découverte des appareils sur le réseau
        self.devices = [("Appareil1", "192.168.1.2"), ("Appareil2", "192.168.1.3")]
        self.update_table()

    def add_device(self):
        # Ajouter un appareil au réseau
        name = simpledialog.askstring("Ajouter Appareil", "Entrez le nom de l'appareil :")
        ip = simpledialog.askstring("Ajouter Appareil", "Entrez l'adresse IP de l'appareil :")
        if name and ip:
            self.devices.append((name, ip))
            self.update_table()
        else:
            messagebox.showwarning("Erreur", "Nom ou IP invalide.")

    def remove_device(self):
        # Supprimer un appareil sélectionné
        selected_item = self.devices_table.selection()
        if not selected_item:
            messagebox.showwarning("Erreur", "Veuillez sélectionner un appareil à supprimer.")
            return

        confirm = messagebox.askyesno("Confirmation", "Êtes-vous sûr de vouloir supprimer cet appareil ?")
        if confirm:
            for item in selected_item:
                values = self.devices_table.item(item, "values")
                self.devices.remove(values)
                self.devices_table.delete(item)

    def block_service(self):
        # Bloquer un service spécifique
        messagebox.showinfo("Bloquer Service", "Fonctionnalité à implémenter.")

    def list_services(self):
        # Lister les services et applications en cours d'exécution
        services_window = tk.Toplevel(self.root)
        services_window.title("Services et Applications")
        services_window.geometry("600x400")

        services_table = ttk.Treeview(services_window, columns=("Nom", "PID"), show='headings', height=20)
        services_table.heading("Nom", text="Nom")
        services_table.heading("PID", text="PID")
        services_table.column("Nom", width=400)
        services_table.column("PID", width=100)
        services_table.pack(fill=tk.BOTH, expand=True)

       
    def update_table(self):
        # Met à jour le tableau des appareils
        for row in self.devices_table.get_children():
            self.devices_table.delete(row)
        for device in self.devices:
            self.devices_table.insert("", "end", values=device)

    def show_about(self):
        # Affiche une boîte de dialogue "À propos"
        messagebox.showinfo("À propos", "Application de Sécurité Réseau\nVersion 1.0")

# Lancer l'application
if __name__ == "__main__":
    root = tk.Tk()
    app = NetworkSecurityApp(root)
    root.mainloop()
os.system("pause")