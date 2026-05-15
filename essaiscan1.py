# Importation des modules nécessaires
import os
import subprocess
import ipaddress
import paramiko
import tkinter as tk
from tkinter import messagebox, ttk, simpledialog, scrolledtext
import psutil
import socket
import time
from tqdm import tqdm

class NetworkSecurityApp:
    """Classe principale de l'application de sécurité réseau"""
    
    def __init__(self, root):
        """Initialisation de l'interface graphique principale"""
        self.root = root
        self.root.title("ComputerScanSecurity - Outil complet de sécurité réseau")
        self.root.geometry("1000x700")
        self.root.configure(bg="gray")
        
        # Variables de classe
        self.devices = []  # Liste pour stocker les appareils détectés
        self.selected_services_table = None  # Référence à la table des services
        
        # Configuration du style de l'interface
        self.style = ttk.Style()
        self.style.configure("TButton", font=("Arial", 10), padding=5)
        self.style.configure("Treeview.Heading", font=("Arial", 10, "bold"))
        self.style.configure("TNotebook.Tab", font=("Arial", 10, "bold"), padding=[10, 5])
        
        # Création du système d'onglets
        self.setup_notebook()
        
        # Configuration du menu
        self.setup_menu()
        
        # Ajout du titre principal
        self.setup_welcome_label()
    
    def setup_notebook(self):
        """Configure le système d'onglets (notebook)"""
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Création des différents onglets
        self.tab_scan = ttk.Frame(self.notebook)
        self.tab_security = ttk.Frame(self.notebook)
        self.tab_services = ttk.Frame(self.notebook)
        self.tab_analysis = ttk.Frame(self.notebook)
        
        # Ajout des onglets au notebook
        self.notebook.add(self.tab_scan, text="Scan Réseau")
        self.notebook.add(self.tab_security, text="Sécurité")
        self.notebook.add(self.tab_services, text="Services")
        self.notebook.add(self.tab_analysis, text="Analyse Système")
        
        # Configuration de chaque onglet
        self.setup_scan_tab()
        self.setup_security_tab()
        self.setup_services_tab()
        self.setup_analysis_tab()
    
    def setup_menu(self):
        """Configure le menu principal de l'application"""
        self.menu_bar = tk.Menu(self.root)
        self.root.config(menu=self.menu_bar)
        
        # Menu Fichier
        self.file_menu = tk.Menu(self.menu_bar, tearoff=0)
        self.file_menu.add_command(label="Quitter", command=self.root.quit)
        self.menu_bar.add_cascade(label="Fichier", menu=self.file_menu)
        
        # Menu Aide
        self.help_menu = tk.Menu(self.menu_bar, tearoff=0)
        self.help_menu.add_command(label="À propos", command=self.show_about)
        self.menu_bar.add_cascade(label="Aide", menu=self.help_menu)
    
    def setup_welcome_label(self):
        """Ajoute le label de bienvenue"""
        welcome_label = tk.Label(self.root, 
                               text="BIENVENUE DANS VOTRE OUTIL D'ANALYSE DE SÉCURITÉ", 
                               font=("Arial", 16), 
                               fg="black", 
                               bg="gray")
        welcome_label.pack(side=tk.TOP, fill=tk.X)
    
    def setup_scan_tab(self):
        """Configure l'onglet de scan réseau"""
        # Frame pour les boutons
        button_frame = tk.Frame(self.tab_scan)
        button_frame.pack(fill=tk.X, pady=10)
        
        # Boutons de l'onglet Scan
        ttk.Button(button_frame, text="Scanner Réseau", command=self.scan_network).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Ajouter un Appareil", command=self.add_device).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Supprimer un Appareil", command=self.remove_device).pack(side=tk.LEFT, padx=5)
        
        # Tableau pour afficher les appareils
        self.devices_table = ttk.Treeview(self.tab_scan, columns=("Nom", "IP"), show='headings', height=15)
        self.devices_table.heading("Nom", text="Nom")
        self.devices_table.heading("IP", text="IP")
        self.devices_table.column("Nom", width=200)
        self.devices_table.column("IP", width=200)
        self.devices_table.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    def setup_security_tab(self):
        """Configure l'onglet de sécurité"""
        security_frame = tk.Frame(self.tab_security)
        security_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Boutons de l'onglet Sécurité
        ttk.Button(security_frame, text="Bloquer un Service", command=self.block_service).pack(pady=5)
        ttk.Button(security_frame, text="Vérifier les règles de pare-feu", command=self.check_firewall_rules).pack(pady=5)
        ttk.Button(security_frame, text="Analyse rapide de sécurité", command=self.quick_security_check).pack(pady=5)
    
    def setup_services_tab(self):
        """Configure l'onglet des services"""
        services_frame = tk.Frame(self.tab_services)
        services_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Bouton principal de l'onglet Services
        ttk.Button(services_frame, text="Lister Services et Applications", command=self.list_services).pack(pady=5)
    
    def setup_analysis_tab(self):
        """Configure l'onglet d'analyse système"""
        analysis_frame = tk.Frame(self.tab_analysis)
        analysis_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Bouton d'analyse
        ttk.Button(analysis_frame, text="Analyser le système", command=self.analyze_system).pack(pady=5)
        
        # Barre de progression
        self.progress = ttk.Progressbar(analysis_frame, orient=tk.HORIZONTAL, length=300, mode='determinate')
        self.progress.pack(pady=10)
        
        # Zone de texte pour les résultats
        self.result_text = scrolledtext.ScrolledText(analysis_frame, height=20, width=100, fg="blue")
        self.result_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    def scan_network(self):
        """Méthode pour scanner le réseau local"""
        self.devices = []  # Réinitialise la liste des appareils
        # Demande à l'utilisateur l'adresse réseau à scanner
        network = simpledialog.askstring("Scanner Réseau", "Entrez l'adresse du réseau (ex: 192.168.1.0/24):")
        
        if network:
            try:
                # Crée un objet réseau à partir de l'adresse fournie
                net = ipaddress.ip_network(network, strict=False)
                
                # Fenêtre de progression
                progress_window = tk.Toplevel(self.root)
                progress_window.title("Scan en cours")
                progress_label = tk.Label(progress_window, text="Scan du réseau en cours...")
                progress_label.pack(pady=10)
                progress = ttk.Progressbar(progress_window, orient=tk.HORIZONTAL, length=300, mode='determinate')
                progress.pack(pady=10)
                progress_window.update()
                
                # Calcule le nombre total d'IP à scanner
                total_ips = len(list(net.hosts()))
                progress['maximum'] = total_ips
                
                # Parcourt toutes les IP du réseau
                for i, ip in enumerate(net.hosts()):
                    ip_str = str(ip)
                    # Teste si l'appareil répond au ping
                    if self.ping_device(ip_str):
                        self.devices.append(("Appareil", ip_str))
                    # Met à jour la barre de progression
                    progress['value'] = i + 1
                    progress_window.update()
                
                # Ferme la fenêtre de progression
                progress_window.destroy()
                # Met à jour le tableau des appareils
                self.update_table()
                
            except ValueError:
                messagebox.showwarning("Erreur", "Adresse réseau invalide.")

    def ping_device(self, ip):
        """Vérifie si un appareil répond au ping"""
        # Pour Windows (-n 1 = un seul ping, -w 1 = timeout de 1ms)
        response = os.system(f"ping -n 1 -w 1 {ip}")
        # Retourne True si le ping a réussi (code de retour 0)
        return response == 0

    def add_device(self):
        """Ajoute un appareil manuellement à la liste"""
        # Demande le nom et l'IP de l'appareil
        name = simpledialog.askstring("Ajouter Appareil", "Entrez le nom de l'appareil :")
        ip = simpledialog.askstring("Ajouter Appareil", "Entrez l'adresse IP de l'appareil :")
        
        if name and ip:
            self.devices.append((name, ip))
            self.update_table()
        else:
            messagebox.showwarning("Erreur", "Nom ou IP invalide.")

    def remove_device(self):
        """Supprime un appareil de la liste"""
        selected_item = self.devices_table.selection()
        if not selected_item:
            messagebox.showwarning("Erreur", "Veuillez sélectionner un appareil à supprimer.")
            return
        
        # Demande confirmation
        confirm = messagebox.askyesno("Confirmation", "Êtes-vous sûr de vouloir supprimer cet appareil ?")
        if confirm:
            for item in selected_item:
                values = self.devices_table.item(item, "values")
                self.devices.remove(values)
                self.devices_table.delete(item)

    def list_services(self):
        """Liste les services et applications sur l'appareil local ou distant"""
        # Crée une nouvelle fenêtre pour afficher les services
        services_window = tk.Toplevel(self.root)
        services_window.title("Services et Applications")
        services_window.geometry("800x400")
        
        # Crée un tableau pour afficher les services
        services_table = ttk.Treeview(services_window, 
                                    columns=("Nom", "PID", "Mémoire", "Nom Hôte"), 
                                    show='headings', 
                                    height=20)
        
        # Configure les colonnes
        services_table.heading("Nom", text="Nom")
        services_table.heading("PID", text="PID")
        services_table.heading("Mémoire", text="Mémoire (Ko)")
        services_table.heading("Nom Hôte", text="Nom Hôte")
        
        services_table.column("Nom", width=300)
        services_table.column("PID", width=100)
        services_table.column("Mémoire", width=120)
        services_table.column("Nom Hôte", width=200)
        services_table.pack(fill=tk.BOTH, expand=True)

        # Stocke la référence à la table pour une utilisation ultérieure
        self.selected_services_table = services_table

        # Demande l'IP de l'appareil à analyser (vide pour local)
        ip = simpledialog.askstring("Services", "Entrez l'adresse IP de l'appareil ou son nom (laissez vide pour local):")

        try:
            if ip:
                # Récupère les services d'un appareil distant via SSH
                hostname, services = self.get_remote_services(ip)
            else:
                # Récupère les services de l'appareil local
                hostname = self.get_local_hostname()
                services = [(proc.info['name'], proc.info['pid'], proc.info['memory_info'].rss // 1024) 
                          for proc in psutil.process_iter(['pid', 'name', 'memory_info'])]

            # Ajoute les services au tableau
            for name, pid, mem in services:
                services_table.insert("", "end", values=(name, pid, mem, hostname))

        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible de récupérer les services : {e}")

    def block_service(self):
        """Bloque/arrête un service sélectionné"""
        if not self.selected_services_table:
            messagebox.showwarning("Aucun processus", "Veuillez d'abord lister les services.")
            return
            
        selected_item = self.selected_services_table.selection()
        if not selected_item:
            messagebox.showwarning("Aucun processus", "Veuillez sélectionner un processus à arrêter.")
            return

        for item in selected_item:
            # Récupère les informations du service sélectionné
            name, pid, _, hostname = self.selected_services_table.item(item, "values")
            
            # Demande confirmation
            confirm = messagebox.askyesno("Confirmer", f"Voulez-vous arrêter le processus {name} (PID {pid}) sur {hostname} ?")
            if not confirm:
                return

            if hostname == self.get_local_hostname():
                # Arrêt d'un processus local
                try:
                    proc = psutil.Process(int(pid))
                    proc.terminate()
                    messagebox.showinfo("Succès", f"Processus {name} arrêté.")
                except Exception as e:
                    messagebox.showerror("Erreur", f"Échec de l'arrêt du processus : {e}")
            else:
                # Arrêt d'un processus distant via SSH
                ip = simpledialog.askstring("SSH", "Entrez l'adresse IP de l'appareil distant :")
                username = simpledialog.askstring("SSH", "Nom d'utilisateur SSH :", initialvalue="root")
                password = simpledialog.askstring("SSH", f"Mot de passe pour {username}@{ip} :", show="*")
                try:
                    ssh = paramiko.SSHClient()
                    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
                    ssh.connect(ip, username=username, password=password)
                    ssh.exec_command(f"kill -9 {pid}")
                    ssh.close()
                    messagebox.showinfo("Succès", f"Processus {name} (PID {pid}) arrêté sur {hostname}.")
                except Exception as e:
                    messagebox.showerror("Erreur SSH", f"Impossible de terminer le processus distant : {e}")

    def get_remote_services(self, ip):
        """Récupère les services d'un appareil distant via SSH"""
        username = simpledialog.askstring("SSH", "Nom d'utilisateur SSH :", initialvalue="root")
        password = simpledialog.askstring("SSH", f"Mot de passe pour {username}@{ip} :", show="*")
        services = []

        try:
            # Configuration de la connexion SSH
            ssh = paramiko.SSHClient()
            ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            ssh.connect(ip, username=username, password=password)
            
            # Exécute la commande pour lister les processus
            stdin, stdout, stderr = ssh.exec_command("ps -eo pid,comm,rss --sort=-rss")
            lines = stdout.readlines()[1:]  # Ignore l'en-tête

            # Parse les résultats
            for line in lines:
                parts = line.split()
                if len(parts) >= 3:
                    pid = int(parts[0])
                    name = parts[1]
                    mem = int(parts[2])
                    services.append((name, pid, mem))

            # Récupère le nom d'hôte distant
            hostname = self.get_hostname_from_ssh(ip, username, password)
            ssh.close()
            return hostname, services

        except Exception as e:
            raise Exception(f"Erreur SSH : {e}")

    def get_local_hostname(self):
        """Récupère le nom d'hôte local"""
        try:
            return socket.gethostname()
        except Exception as e:
            return f"Erreur : {e}"

    def get_hostname_from_ssh(self, ip, username="root", password=None):
        """Récupère le nom d'hôte d'un appareil distant via SSH"""
        if password is None:
            password = simpledialog.askstring("SSH", "Mot de passe SSH :", show="*")
        try:
            ssh = paramiko.SSHClient()
            ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            ssh.connect(ip, username=username, password=password)
            stdin, stdout, stderr = ssh.exec_command("hostname")
            hostname = stdout.read().decode().strip()
            ssh.close()
            return hostname
        except Exception as e:
            return f"Erreur SSH : {e}"

    def update_table(self):
        """Met à jour le tableau des appareils"""
        # Efface les anciennes données
        for row in self.devices_table.get_children():
            self.devices_table.delete(row)
        
        # Ajoute les nouvelles données
        for device in self.devices:
            self.devices_table.insert("", "end", values=device)

    def show_about(self):
        """Affiche la boîte de dialogue 'À propos'"""
        messagebox.showinfo("À propos", 
                          "ComputerScanSecurity - Outil complet de sécurité réseau\n\n"
                          "Version 2.0\n\n"
                          "Fonctionnalités:\n"
                          "- Scan réseau\n"
                          "- Gestion des services\n"
                          "- Analyse de sécurité\n"
                          "- Contrôle des processus\n"
                          "- Vérification des pare-feu")
    
    def analyze_system(self):
        """Effectue une analyse complète du système"""
        # Initialise la progression
        self.progress['value'] = 0
        self.root.update()
        
        # Efface les résultats précédents
        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(tk.END, "Analyse du système en cours...\n")
        self.root.update()
        
        # Étape 1: Vérification de l'antivirus
        self.progress['value'] = 25
        self.result_text.insert(tk.END, "\n=== ANTIVIRUS ===\n")
        self.root.update()
        
        try:
            antivirus_info = self.get_antivirus_info()
            self.result_text.insert(tk.END, antivirus_info)
        except Exception as e:
            self.result_text.insert(tk.END, f"Erreur lors de la vérification de l'antivirus: {str(e)}")
        
        # Étape 2: Vérification du pare-feu
        self.progress['value'] = 50
        self.result_text.insert(tk.END, "\n\n=== PARE-FEU ===\n")
        self.root.update()
        
        try:
            firewall_info = self.get_firewall_info()
            self.result_text.insert(tk.END, firewall_info)
        except Exception as e:
            self.result_text.insert(tk.END, f"Erreur lors de la vérification du pare-feu: {str(e)}")
        
        # Étape 3: Connexions réseau
        self.progress['value'] = 75
        self.result_text.insert(tk.END, "\n\n=== CONNEXIONS RÉSEAU ===\n")
        self.root.update()
        
        try:
            connections = self.get_network_connections()
            self.result_text.insert(tk.END, connections)
        except Exception as e:
            self.result_text.insert(tk.END, f"Erreur lors de la vérification des connexions réseau: {str(e)}")
        
        # Termine l'analyse
        self.progress['value'] = 100
        self.result_text.insert(tk.END, "\n\n=== ANALYSE TERMINÉE ===\n")
        self.root.update()
    
    def get_antivirus_info(self):
        """Récupère les informations sur l'antivirus via PowerShell"""
        try:
            result = subprocess.check_output(
                "powershell Get-CimInstance -Namespace root/securitycenter2 -ClassName AntiVirusProduct",
                shell=True, text=True
            )
            return result
        except subprocess.CalledProcessError as e:
            return f"Erreur lors de la récupération des informations sur l'antivirus : {e.output}"
    
    def get_firewall_info(self):
        """Récupère les informations sur le pare-feu via PowerShell"""
        try:
            result = subprocess.check_output(
                "powershell Get-NetFirewallProfile",
                shell=True, text=True
            )
            return result
        except subprocess.CalledProcessError as e:
            return f"Erreur lors de la récupération des informations sur le pare-feu : {e.output}"
    
    def get_network_connections(self):
        """Récupère les connexions réseau actives"""
        try:
            connections = psutil.net_connections()
            result = "Connexions actives:\n"
            for conn in connections:
                result += f"{conn.laddr} -> {conn.raddr if conn.raddr else 'Local'} | Statut: {conn.status}\n"
            return result
        except Exception as e:
            return f"Erreur lors de la récupération des connexions: {str(e)}"
    
    def check_firewall_rules(self):
        """Vérifie les règles du pare-feu"""
        try:
            # Récupère les règles via PowerShell
            rules = subprocess.check_output(
                "powershell Get-NetFirewallRule | Select-Object DisplayName, Enabled, Direction, Action | Format-Table -AutoSize",
                shell=True, text=True
            )
            
            # Affiche les règles dans une nouvelle fenêtre
            rules_window = tk.Toplevel(self.root)
            rules_window.title("Règles de pare-feu")
            rules_text = scrolledtext.ScrolledText(rules_window, width=100, height=30)
            rules_text.pack(fill=tk.BOTH, expand=True)
            rules_text.insert(tk.END, rules)
        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible de récupérer les règles du pare-feu: {str(e)}")
    
    def quick_security_check(self):
        """Effectue une vérification rapide de sécurité"""
        try:
            # Vérifie l'état de Windows Defender
            defender_status = subprocess.check_output(
                "powershell Get-MpComputerStatus",
                shell=True, text=True
            )
            
            # Vérifie l'état du pare-feu
            firewall_status = subprocess.check_output(
                "powershell Get-NetFirewallProfile | Select-Object Name, Enabled | Format-Table -AutoSize",
                shell=True, text=True
            )
            
            # Vérifie les services en cours d'exécution
            services_status = subprocess.check_output(
                "powershell Get-Service | Where-Object { $_.Status -eq 'Running' } | Select-Object DisplayName, Status | Format-Table -AutoSize",
                shell=True, text=True
            )
            
            # Affiche les résultats dans une fenêtre avec onglets
            result_window = tk.Toplevel(self.root)
            result_window.title("Vérification rapide de sécurité")
            
            notebook = ttk.Notebook(result_window)
            notebook.pack(fill=tk.BOTH, expand=True)
            
            # Onglet Windows Defender
            defender_tab = ttk.Frame(notebook)
            defender_text = scrolledtext.ScrolledText(defender_tab, width=100, height=15)
            defender_text.pack(fill=tk.BOTH, expand=True)
            defender_text.insert(tk.END, defender_status)
            notebook.add(defender_tab, text="Windows Defender")
            
            # Onglet Pare-feu
            firewall_tab = ttk.Frame(notebook)
            firewall_text = scrolledtext.ScrolledText(firewall_tab, width=100, height=15)
            firewall_text.pack(fill=tk.BOTH, expand=True)
            firewall_text.insert(tk.END, firewall_status)
            notebook.add(firewall_tab, text="Pare-feu")
            
            # Onglet Services
            services_tab = ttk.Frame(notebook)
            services_text = scrolledtext.ScrolledText(services_tab, width=100, height=15)
            services_text.pack(fill=tk.BOTH, expand=True)
            services_text.insert(tk.END, services_status)
            notebook.add(services_tab, text="Services")
            
        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible d'effectuer la vérification rapide: {str(e)}")

# Point d'entrée principal
if __name__ == "__main__":
    root = tk.Tk()
    app = NetworkSecurityApp(root)
    root.mainloop()