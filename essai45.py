import os
import subprocess
import ipaddress
import tkinter as tk
from tkinter import messagebox, ttk, simpledialog
import _wmi  # Importation de la bibliothèque WMI
import scapy.all as scapy  # Ajout de la bibliothèque Scapy pour scanner le réseau
import socket  # Importation de la bibliothèque socket pour obtenir les noms d'hôte
import psutil  # Pour obtenir des détails supplémentaires sur les processus (mémoire, etc.)

class NetworkSecurityApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sécurité Réseau")
        self.root.geometry("800x500")
        
        self.devices = []
        
        # Configuration du style pour les widgets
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
        self.devices_table = ttk.Treeview(self.main_frame, columns=("Nom", "IP", "Nom Hôte"), show='headings', height=15)
        self.devices_table.heading("Nom", text="Nom")
        self.devices_table.heading("IP", text="IP")
        self.devices_table.heading("Nom Hôte", text="Nom Hôte")
        self.devices_table.column("Nom", width=200)
        self.devices_table.column("IP", width=200)
        self.devices_table.column("Nom Hôte", width=200)
        self.devices_table.pack(fill=tk.BOTH, expand=True)
    
    def scan_network(self):
        # Scanne un réseau local en utilisant Scapy
        self.devices = []
        network = simpledialog.askstring("Scanner Réseau", "Entrez l'adresse du réseau (ex: 192.168.1.0/24):")
        
        if network:
            try:
                net = ipaddress.ip_network(network, strict=False)
                for ip in net.hosts():
                    ip_str = str(ip)
                    if self.ping_device(ip_str):
                        # Obtenir le nom d'hôte de l'appareil (si disponible)
                        hostname = self.get_hostname_from_ip(ip_str)
                        self.devices.append((hostname, ip_str, hostname))
                self.update_table()
            except ValueError:
                messagebox.showwarning("Erreur", "Adresse réseau invalide.")
    
    def ping_device(self, ip):
        # Utilise scapy pour envoyer un ping
        response = scapy.sr1(scapy.IP(dst=ip)/scapy.ICMP(), timeout=1, verbose=False)
        return response is not None
    
    def add_device(self):
        name = simpledialog.askstring("Ajouter Appareil", "Entrez le nom de l'appareil :")
        ip = simpledialog.askstring("Ajouter Appareil", "Entrez l'adresse IP de l'appareil :")
        if name and ip:
            # Obtenir le nom d'hôte de l'appareil
            hostname = self.get_hostname_from_ip(ip)
            self.devices.append((name, ip, hostname))
            self.update_table()
        else:
            messagebox.showwarning("Erreur", "Nom ou IP invalide.")
    
    def remove_device(self):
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
        messagebox.showinfo("Bloquer Service", "Fonctionnalité à implémenter.")
    
    def list_services(self):
        services_window = tk.Toplevel(self.root)
        services_window.title("Services et Applications")
        services_window.geometry("800x400")
        
        services_table = ttk.Treeview(services_window, columns=("Nom", "PID", "Mémoire", "Nom Hôte", "Action"), show='headings', height=20)
        services_table.heading("Nom", text="Nom")
        services_table.heading("PID", text="PID")
        services_table.heading("Mémoire", text="Mémoire (Ko)")
        services_table.heading("Nom Hôte", text="Nom Hôte")
        services_table.heading("Action", text="Action")
        services_table.column("Nom", width=400)
        services_table.column("PID", width=100)
        services_table.column("Mémoire", width=150)
        services_table.column("Nom Hôte", width=200)
        services_table.column("Action", width=100)
        services_table.pack(fill=tk.BOTH, expand=True)
        
        ip = simpledialog.askstring("Services", "Entrez l'adresse IP de l'appareil ou son nom (Laisser vide pour l'ordinateur local) :")
        
        try:
            # Connexion WMI locale ou distante selon l'adresse IP donnée
            if ip:
                # Connexion à un appareil distant via WMI
                conn = wmi.WMI(computer=ip)
                hostname = self.get_hostname_from_ip(ip)  # Récupérer le nom d'hôte distant
            else:
                # Connexion à la machine locale
                conn = wmi.WMI()
                hostname = self.get_local_hostname()  # Récupérer le nom d'hôte local
            
            # Liste des services en cours d'exécution sur la machine
            for process in conn.Win32_Service():
                name = process.Name
                pid = process.ProcessId
                mem_usage = self.get_memory_usage(pid)
                services_table.insert("", "end", values=(name, pid, mem_usage, hostname, self.create_stop_button(pid)))
        
        except wmi.x_wmi as e:
            messagebox.showerror("Erreur", f"Impossible de récupérer les services : {e}")
    
    def create_stop_button(self, pid):
        # Créer un bouton pour arrêter le service
        return ttk.Button(text="Arrêter", command=lambda: self.stop_service(pid))
    
    def stop_service(self, pid):
        try:
            # Utilise WMI pour arrêter un service avec un PID donné
            conn = wmi.WMI()
            service = conn.Win32_Service(ProcessId=pid)
            for s in service:
                s.StopService()
            messagebox.showinfo("Succès", "Service arrêté avec succès.")
        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible d'arrêter le service : {e}")
    
    def update_table(self):
        for row in self.devices_table.get_children():
            self.devices_table.delete(row)
        for device in self.devices:
            self.devices_table.insert("", "end", values=device)
    
    def get_local_hostname(self):
        try:
            hostname = socket.gethostname()  # Obtient le nom de l'hôte local
            return hostname
        except Exception as e:
            return f"Erreur lors de l'obtention du nom d'hôte : {e}"
    
    def get_hostname_from_ip(self, ip):
        try:
            hostname, _, _ = socket.gethostbyaddr(ip)  # Récupère le nom d'hôte de l'adresse IP
            return hostname
        except socket.herror:
            return "Nom d'hôte introuvable"  # En cas d'erreur (par exemple, si l'IP ne correspond à aucun nom d'hôte)
        except Exception as e:
            return f"Erreur : {e}"
    
    def get_memory_usage(self, pid):
        # Utilise psutil pour obtenir l'utilisation de la mémoire par un processus donné
        try:
            process = psutil.Process(pid)
            memory_info = process.memory_info()
            return memory_info.rss // 1024  # Retourne la mémoire en Ko
        except psutil.NoSuchProcess:
            return "N/A"  # Si le processus n'existe plus
    
    def show_about(self):
        messagebox.showinfo("À propos", "Application de Sécurité Réseau\nVersion 1.0")

if __name__ == "__main__":
    root = tk.Tk()
    root.title("computerscansecurity")
    root.configure(bg="gray")
    app = NetworkSecurityApp(root)
    root.mainloop()
