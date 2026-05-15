
#coding: utf-8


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
import threading
import tqdm as tqdm
import random

class Eyes:
    """Classe principale de l'application de sécurité réseau"""
    
    def __init__(self, root):
        """Initialisation de l'interface graphique principale"""
        self.root = root
        self.root.title("Eyes-Net : Outil de sécurité ")
        self.root.geometry("1100x750")
        
        # Couleurs vives
        self.colors = {
            'background': '#2C3E50',
            'button': '#3498DB',
            'button_hover': '#2980B9',
            'text': '#ECF0F1',
            'highlight': '#E74C3C',
            'success': '#2ECC71',
            'warning': '#F39C12',
            'tab_active': '#1ABC9C',
            'tab_inactive': '#7F8C8D' 
            }
        
        self.root.configure(bg=self.colors['background'] )
        
        # Variables de classe
        self.devices = []  #  creer une Liste vide pour stocker les appareils détectés
        self.selected_services_table = None  # Référence à la table des services
        self.network_connections = {}  # Dictionnaire pour suivre les connexions
        
        # Configuration du style de l'interface
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Configuration des styles
        self.configure_styles()
        
        # Création du système d'onglets
        self.setup_notebook()
        
        # Configuration du menu
        self.setup_menu()
        
        # Ajout du titre principal
        self.setup_welcome_label()
        
        # Ajout du chatbot
        self.setup_chatbot()
    
    def configure_styles(self):
        """Configure les styles de l'interface"""
        # Style des boutons
        self.style.configure("TButton", 
                           font=("Arial", 10, "bold"), 
                           padding=8,
                           background=self.colors['button'],
                           foreground=self.colors['text'])
        
        self.style.map("TButton",
                      background=[('active', self.colors['button_hover'])])
        
        # Style des onglets
        self.style.configure("TNotebook", background=self.colors['background'])
        self.style.configure("TNotebook.Tab", 
                            font=("Arial", 10, "bold"), 
                            padding=[15, 5],
                            background=self.colors['tab_inactive'],
                            foreground=self.colors['text'])
        
        self.style.map("TNotebook.Tab",
                      background=[('selected', self.colors['tab_active'])],
                      foreground=[('selected', self.colors['text'])])
        
        # Style des Treeview
        self.style.configure("Treeview",
                            background="#ECF0F1",#gere la couleur de font de l'terface service
                            fieldbackground="#blue",
                            foreground="#2C3E50",
                            rowheight=25)
        
        self.style.configure("Treeview.Heading", 
                            font=("Arial", 10, "bold"),
                            background=self.colors['button'],
                            foreground=self.colors['text'])
        
        # Style des labels
        self.style.configure("TLabel", 
                           background=self.colors['background'],
                           foreground=self.colors['text'])
    
    def setup_notebook(self):
        """Configure le système d'onglets (notebook)"""
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Création des différents onglets
        self.tab_scan = ttk.Frame(self.notebook)
        self.tab_security = ttk.Frame(self.notebook)
        self.tab_services = ttk.Frame(self.notebook)
        self.tab_analysis = ttk.Frame(self.notebook)
        self.tab_chatbot = ttk.Frame(self.notebook)
        
        # Ajout des onglets au notebook
        self.notebook.add(self.tab_scan, text="Scan Réseau")
        self.notebook.add(self.tab_security, text="Sécurité")
        self.notebook.add(self.tab_services, text="Services")
        self.notebook.add(self.tab_analysis, text="Analyse Système")
        self.notebook.add(self.tab_chatbot, text="Assistant")
        
        # Configuration de chaque onglet
        self.setup_scan_tab()
        self.setup_security_tab()
        self.setup_services_tab()
        self.setup_analysis_tab()
    
    def setup_menu(self):
        """Configure le menu principal de l'application"""
        self.menu_bar = tk.Menu(self.root, bg=self.colors['background'], fg=self.colors['text'])
        self.root.config(menu=self.menu_bar)
        
        # Menu Fichier
        self.file_menu = tk.Menu(self.menu_bar, tearoff=0, bg=self.colors['background'], fg=self.colors['text'])
        self.file_menu.add_command(label="Quitter", command=self.root.quit)
        self.menu_bar.add_cascade(label="Fichier", menu=self.file_menu)
        
        # Menu Aide
        self.help_menu = tk.Menu(self.menu_bar, tearoff=0, bg=self.colors['background'], fg=self.colors['text'])
        self.help_menu.add_command(label="À propos", command=self.show_about)
        self.menu_bar.add_cascade(label="Aide", menu=self.help_menu)
    
    def setup_welcome_label(self):
        """Ajoute le label de bienvenue"""
        welcome_label = tk.Label(self.root, 
                               text="BIENVENUE DANS VOTRE OUTIL D'ANALYSE DE SÉCURITÉ", 
                               font=("Times New Roman", 16, "bold"), 
                               fg=self.colors['highlight'], 
                               bg=self.colors['background'])
        welcome_label.pack(side=tk.TOP, fill=tk.X, pady=10)
    
    def setup_scan_tab(self):
        """Configure l'onglet de scan réseau"""
        # Frame pour les boutons
        button_frame = tk.Frame(self.tab_scan, bg=self.colors['background'])
        button_frame.pack(fill=tk.X, pady=10)
        
        # Boutons de l'onglet Scan
        ttk.Button(button_frame, text="Scanner Réseau", command=self.scan_network).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Ajouter un Appareil", command=self.add_device).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Supprimer un Appareil", command=self.remove_device).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Accéder à l'appareil", command=self.access_device).pack(side=tk.LEFT, padx=5)
        
        # Tableau pour afficher les appareils
        self.devices_table = ttk.Treeview(self.tab_scan, columns=("Nom", "IP", "Statut"), show='headings', height=15)
        self.devices_table.heading("Nom", text="Nom")
        self.devices_table.heading("IP", text="IP")
        self.devices_table.heading("Statut", text="Statut")
        self.devices_table.column("Nom", width=200)
        self.devices_table.column("IP", width=150)
        self.devices_table.column("Statut", width=100)
        self.devices_table.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Ajout d'un tag pour les appareils connectés/déconnectés
        self.devices_table.tag_configure('connected', foreground='green')
        self.devices_table.tag_configure('disconnected', foreground='red')
    
    def setup_security_tab(self):
        """Configure l'onglet de sécurité"""
        security_frame = tk.Frame(self.tab_security, bg=self.colors['background'])
        security_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Boutons de l'onglet Sécurité
        ttk.Button(security_frame, text="Bloquer un Service", command=self.block_service).pack(pady=5)
        ttk.Button(security_frame, text="Vérifier les règles de pare-feu", command=self.check_firewall_rules).pack(pady=5)
        ttk.Button(security_frame, text="Analyse rapide de sécurité", command=self.quick_security_check).pack(pady=5)
        ttk.Button(security_frame, text="Gérer les connexions réseau", command=self.manage_connections).pack(pady=5)
    
    def setup_services_tab(self):
        """Configure l'onglet des services"""
        services_frame = tk.Frame(self.tab_services, bg=self.colors['background'])
        services_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Bouton principal de l'onglet Services
        ttk.Button(services_frame, text="Lister Services et Applications", command=self.list_services).pack(pady=5)
    
    def setup_analysis_tab(self):
        """Configure l'onglet d'analyse système"""
        analysis_frame = tk.Frame(self.tab_analysis, bg=self.colors['background'])
        analysis_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Bouton d'analyse
        ttk.Button(analysis_frame, text="Analyser le système", command=self.analyze_system).pack(pady=5)
        
        # Barre de progression
        self.progress = ttk.Progressbar(analysis_frame, orient=tk.HORIZONTAL, length=300, mode='determinate')
        self.progress.pack(pady=10)
        
        # Zone de texte pour les résultats
        self.result_text = scrolledtext.ScrolledText(analysis_frame, height=20, width=100, 
                                                   fg="#2C3E50", bg="#ECF0F1", font=("Arial", 10))
        self.result_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    def setup_chatbot(self):
        """Configure l'onglet du chatbot assistant"""
        chatbot_frame = tk.Frame(self.tab_chatbot, bg=self.colors['background'])
        chatbot_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Zone de conversation
        self.chat_history = scrolledtext.ScrolledText(chatbot_frame, height=20, width=80,
                                                     bg="#ECF0F1", fg="#2C3E50", font=("Times New Roman", 10))
        self.chat_history.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.chat_history.insert(tk.END, "Assistant: Bonjour! Comment puis-je vous aider avec votre réseau aujourd'hui?\n")
        self.chat_history.config(state=tk.DISABLED)
        
        # Frame pour l'entrée utilisateur
        input_frame = tk.Frame(chatbot_frame, bg=self.colors['background'])
        input_frame.pack(fill=tk.X, pady=10)
        
        self.user_input = tk.Entry(input_frame, width=70, font=("Arial", 10))
        self.user_input.pack(side=tk.LEFT, padx=5)
        self.user_input.bind("<Return>", lambda event: self.process_chat_input())
        
        ttk.Button(input_frame, text="Envoyer", command=self.process_chat_input).pack(side=tk.LEFT)
        
        # Suggestions rapides
        quick_actions_frame = tk.Frame(chatbot_frame, bg=self.colors['background'])
        quick_actions_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(quick_actions_frame, text="Actions rapides:", 
                bg=self.colors['background'], fg=self.colors['text']).pack(side=tk.LEFT)
        
        suggestions = ["Scanner réseau", "Liste appareils", "Vérifier sécurité", "Aide"]
        for suggestion in suggestions:
            ttk.Button(quick_actions_frame, text=suggestion, width=15,
                      command=lambda s=suggestion: self.quick_chat_action(s)).pack(side=tk.LEFT, padx=2)
    
    def process_chat_input(self):
        """Traite l'entrée de l'utilisateur dans le chatbot"""
        user_text = self.user_input.get()
        if not user_text:
            return
            
        self.chat_history.config(state=tk.NORMAL)
        self.chat_history.insert(tk.END, f"Vous: {user_text}\n")
        
        # Réponses préprogrammées du chatbot
        responses = {
            "bonjour": "Bonjour! Comment puis-je vous aider avec votre réseau aujourd'hui?",
            "aide": "Je peux vous aider avec:\n- Analyse du réseau\n- Gestion des appareils\n- Sécurité réseau\n- Dépannage\nDites-moi ce dont vous avez besoin!",
            "scanner réseau": "Je lance un scan réseau pour vous...",
            "liste appareils": "Voici la liste des appareils détectés sur votre réseau:",
            "vérifier sécurité": "Je vérifie la sécurité de votre réseau...",
            "merci": "Je vous en prie! N'hésitez pas si vous avez d'autres questions.",
            "au revoir": "Au revoir! N'hésitez pas à revenir si vous avez besoin d'aide."
            "yo" "how mon cho petit. "
        }
        
        response = "Je ne comprends pas votre demande. Tapez 'aide' pour voir ce que je peux faire."
        for key in responses:
            if key in user_text.lower():
                response = responses[key]
                break
        
        # Actions spéciales pour certaines commandes
        if "scanner réseau" in user_text.lower():
            self.chat_history.insert(tk.END, f"Assistant: {response}\n")
            self.scan_network()
        elif "liste appareils" in user_text.lower():
            self.chat_history.insert(tk.END, f"Assistant: {response}\n")
            if self.devices:
                for device in self.devices:
                    self.chat_history.insert(tk.END, f"- {device[0]} ({device[1]})\n")
            else:
                self.chat_history.insert(tk.END, "Aucun appareil détecté. Voulez-vous scanner le réseau?\n")
        elif "vérifier sécurité" in user_text.lower():
            self.chat_history.insert(tk.END, f"Assistant: {response}\n")
            self.quick_security_check()
        else:
            self.chat_history.insert(tk.END, f"Assistant: {response}\n")
        
        self.chat_history.config(state=tk.DISABLED)
        self.chat_history.see(tk.END)
        self.user_input.delete(0, tk.END)
    
    def quick_chat_action(self, action):
        """Gère les actions rapides du chatbot"""
        self.user_input.delete(0, tk.END)
        self.user_input.insert(0, action)
        self.process_chat_input()
    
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
                progress_window.geometry("400x150")
                
                progress_label = tk.Label(progress_window, text="Scan du réseau en cours...", font=("Arial", 10))
                progress_label.pack(pady=10)
                
                progress = ttk.Progressbar(progress_window, orient=tk.HORIZONTAL, length=300, mode='determinate')
                progress.pack(pady=10)
                
                status_label = tk.Label(progress_window, text="", font=("Arial", 9))
                status_label.pack(pady=5)
                
                progress_window.update()
                
                # Calcule le nombre total d'IP à scanner
                total_ips = len(list(net.hosts()))
                progress['maximum'] = total_ips
                
                # Parcourt toutes les IP du réseau
                for i, ip in enumerate(net.hosts()):
                    ip_str = str(ip)
                    status_label.configure(text=f"Scan de {ip_str}...")

                    progress_window.update()
                    
                    # Teste si l'appareil répond au ping
                    if self.ping_device(ip_str):
                        try:
                            hostname = socket.getfqdn(ip_str)
                            if not hostname or hostname == ip_str:
                                hostname = f"Appareil-{ip_str.replace('.', '-')}"
                            self.devices.append((hostname, ip_str, "Connecté"))
                            self.network_connections[ip_str] = True
                        except:
                            self.devices.append((f"Appareil-{ip_str.replace('.', '-')}", ip_str, "Connecté"))
                            self.network_connections[ip_str] = True
                    
                    # Met à jour la barre de progression
                    progress['value'] = i + 1
                    progress_window.update()
                
                # Ferme la fenêtre de progression
                progress_window.destroy()
                # Met à jour le tableau des appareils
                self.update_table()
                
                messagebox.showinfo("Scan terminé", f"{len(self.devices)} appareils trouvés sur le réseau.")
                
            except ValueError:
                messagebox.showwarning("Erreur", "Adresse réseau invalide.")

    def ping_device(self, ip):
        """Vérifie si un appareil répond au ping"""
        # Pour Windows (-n 1 = un seul ping, -w 1 = timeout de 1ms)
        response = os.system(f"ping -n 1 -w 1 {ip} > nul 2>&1")
        # Retourne True si le ping a réussi (code de retour 0)
        return response == 0

    def add_device(self):
        """Ajoute un appareil manuellement à la liste"""
        # Demande le nom et l'IP de l'appareil
        name = simpledialog.askstring("Ajouter Appareil", "Entrez le nom de l'appareil :")
        ip = simpledialog.askstring("Ajouter Appareil", "Entrez l'adresse IP de l'appareil :")
        
        if name and ip:
            # Vérifie si l'appareil est connecté
            status = "Connecté" if self.ping_device(ip) else "Déconnecté"
            self.devices.append((name, ip, status))
            self.network_connections[ip] = (status == "Connecté")
            self.update_table()
        else:
            messagebox.showwarning("Erreur", "Nom ou IP invalide.")

    def remove_device(self):
        """Supprime un appareil de la liste et le déconnecte du réseau"""
        selected_item = self.devices_table.selection()
        if not selected_item:
            messagebox.showwarning("Erreur", "Veuillez sélectionner un appareil à supprimer.")
            return
        
        # Demande confirmation
        confirm = messagebox.askyesno("Confirmation", "Êtes-vous sûr de vouloir supprimer cet appareil ?")
        if confirm:
            for item in selected_item:
                values = self.devices_table.item(item, "values")
                ip = values[1]
                
                # Déconnecte l'appareil (simulation)
                if ip in self.network_connections:
                    self.network_connections[ip] = False
                
                # Supprime de la liste
                self.devices = [d for d in self.devices if d[1] != ip]
                
                # Met à jour le tableau
                self.update_table()
                
                messagebox.showinfo("Succès", f"L'appareil {values[0]} a été supprimé et déconnecté du réseau.")

    def access_device(self):
        """Accède à un appareil sans SSH"""
        selected_item = self.devices_table.selection()
        if not selected_item:
            messagebox.showwarning("Erreur", "Veuillez sélectionner un appareil.")
            return
        
        item = selected_item[0]
        values = self.devices_table.item(item, "values")
        ip = values[1]
        name = values[0]
        
        # Vérifie si l'appareil est connecté
        if values[2] != "Connecté":
            messagebox.showwarning("Erreur", f"L'appareil {name} n'est pas connecté au réseau.")
            return
        
        # Options d'accès
        access_window = tk.Toplevel(self.root)
        access_window.title(f"Accès à {name} ({ip})")
        access_window.geometry("400x300")
        
        tk.Label(access_window, text=f"Options d'accès pour {name} ({ip})", 
                font=("Arial", 12, "bold")).pack(pady=10)
        
        # Boutons d'accès
        ttk.Button(access_window, text="Ping", 
                  command=lambda: self.ping_device_window(ip)).pack(pady=5, fill=tk.X, padx=20)
        
        ttk.Button(access_window, text="Scan des ports", 
                  command=lambda: self.scan_ports_window(ip)).pack(pady=5, fill=tk.X, padx=20)
        
        ttk.Button(access_window, text="Informations réseau", 
                  command=lambda: self.show_network_info(ip)).pack(pady=5, fill=tk.X, padx=20)
        
        ttk.Button(access_window, text="Partage de fichiers", 
                  command=lambda: self.file_sharing_window(ip)).pack(pady=5, fill=tk.X, padx=20)
    
    def ping_device_window(self, ip):
        """Affiche les résultats du ping vers un appareil"""
        ping_window = tk.Toplevel(self.root)
        ping_window.title(f"Ping vers {ip}")
        ping_window.geometry("500x300")
        
        text_area = scrolledtext.ScrolledText(ping_window, wrap=tk.WORD, width=60, height=15)
        text_area.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
        
        def run_ping():
            text_area.insert(tk.END, f"Envoi de ping vers {ip}...\n")
            ping_window.update()
            
            try:
                process = subprocess.Popen(f"ping {ip}", stdout=subprocess.PIPE, 
                                         stderr=subprocess.PIPE, shell=True, text=True)
                
                while True:
                    output = process.stdout.readline()
                    if output == '' and process.poll() is not None:
                        break
                    if output:
                        text_area.insert(tk.END, output)
                        text_area.see(tk.END)
                        ping_window.update()
                
                text_area.insert(tk.END, "\nPing terminé.\n")
            except Exception as e:
                text_area.insert(tk.END, f"Erreur: {str(e)}\n")
        
        # Lance le ping dans un thread séparé
        threading.Thread(target=run_ping, daemon=True).start()
    
    def scan_ports_window(self, ip):
        """Affiche une fenêtre pour scanner les ports d'un appareil"""
        scan_window = tk.Toplevel(self.root)
        scan_window.title(f"Scan des ports pour {ip}")
        scan_window.geometry("500x400")
        
        tk.Label(scan_window, text=f"Scan des ports pour {ip}", 
                font=("Arial", 12, "bold")).pack(pady=10)
        
        # Sélection des ports
        port_frame = tk.Frame(scan_window)
        port_frame.pack(pady=5)
        
        tk.Label(port_frame, text="Ports à scanner (ex: 80 ou 20-80):").pack(side=tk.LEFT)
        port_entry = tk.Entry(port_frame, width=15)
        port_entry.pack(side=tk.LEFT, padx=5)
        port_entry.insert(0, "20-80")
        
        # Zone de résultats
        result_text = scrolledtext.ScrolledText(scan_window, wrap=tk.WORD, width=60, height=15)
        result_text.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
        
        def start_scan():
            ports = port_entry.get()
            result_text.delete(1.0, tk.END)
            result_text.insert(tk.END, f"Début du scan des ports {ports} sur {ip}...\n")
            scan_window.update()
            
            try:
                if '-' in ports:
                    start, end = map(int, ports.split('-'))
                    ports_range = range(start, end+1)
                else:
                    ports_range = [int(ports)]
                
                for port in ports_range:
                    result_text.insert(tk.END, f"Test du port {port}... ")
                    scan_window.update()
                    
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.settimeout(0.5)
                    result = sock.connect_ex((ip, port))
                    sock.close()
                    
                    if result == 0:
                        result_text.insert(tk.END, "OUVERT\n")
                        try:
                            service = socket.getservbyport(port)
                            result_text.insert(tk.END, f"  Service: {service}\n")
                        except:
                            pass
                    else:
                        result_text.insert(tk.END, "FERMÉ\n")
                    
                    scan_window.update()
                
                result_text.insert(tk.END, "\nScan terminé.\n")
            except Exception as e:
                result_text.insert(tk.END, f"\nErreur: {str(e)}\n")
        
        ttk.Button(scan_window, text="Démarrer le scan", command=start_scan).pack(pady=5)
    
    def show_network_info(self, ip):
        """Affiche les informations réseau d'un appareil"""
        info_window = tk.Toplevel(self.root)
        info_window.title(f"Informations réseau pour {ip}")
        info_window.geometry("500x300")
        
        text_area = scrolledtext.ScrolledText(info_window, wrap=tk.WORD, width=60, height=15)
        text_area.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
        
        try:
            # Récupère le nom d'hôte
            hostname = socket.getfqdn(ip)
            text_area.insert(tk.END, f"Nom d'hôte: {hostname}\n\n")
            
            # Exécute la commande tracert
            text_area.insert(tk.END, "Tracert:\n")
            process = subprocess.Popen(f"tracert {ip}", stdout=subprocess.PIPE, 
                                     stderr=subprocess.PIPE, shell=True, text=True)
            
            for line in process.stdout:
                text_area.insert(tk.END, line)
                info_window.update()
            
            text_area.insert(tk.END, "\nInformations supplémentaires:\n")
            
            # Vérifie si l'appareil répond aux requêtes HTTP
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(2)
                s.connect((ip, 80))
                text_area.insert(tk.END, "- Service HTTP (port 80) disponible\n")
                s.close()
            except:
                text_area.insert(tk.END, "- Service HTTP (port 80) indisponible\n")
            
        except Exception as e:
            text_area.insert(tk.END, f"Erreur: {str(e)}\n")
    
    def file_sharing_window(self, ip):
        """Affiche une fenêtre pour le partage de fichiers (simulé)"""
        share_window = tk.Toplevel(self.root)
        share_window.title(f"Partage de fichiers avec {ip}")
        share_window.geometry("500x300")
        
        tk.Label(share_window, text=f"Options de partage avec {ip}", 
                font=("Arial", 12, "bold")).pack(pady=10)
        # Liste des fichiers partagés (simulée)
        file_frame = tk.Frame(share_window)
        file_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        tk.Label(file_frame, text="Fichiers disponibles:").pack(anchor=tk.W)
        
        file_list = tk.Listbox(file_frame, height=5)
        file_list.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # Ajoute des fichiers fictifs
        for i in range(1, 6):
            file_list.insert(tk.END, f"Document_{i}.txt")
        
        # Boutons d'action
        button_frame = tk.Frame(share_window)
        button_frame.pack(pady=10)
        
        ttk.Button(button_frame, text="Télécharger", 
                  command=lambda: messagebox.showinfo("Info", "Fonctionnalité simulée - Téléchargement démarré")).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(button_frame, text="Partager un fichier", 
                  command=lambda: messagebox.showinfo("Info", "Fonctionnalité simulée - Fichier partagé")).pack(side=tk.LEFT, padx=5)
    
    def manage_connections(self):
        """Gère les connexions réseau actives"""
        conn_window = tk.Toplevel(self.root)
        conn_window.title("Gestion des connexions réseau")
        conn_window.geometry("700x500")
        
        # Liste des connexions
        conn_tree = ttk.Treeview(conn_window, columns=("Appareil", "IP", "Statut", "Type"), show='headings')
        conn_tree.heading("Appareil", text="Appareil")
        conn_tree.heading("IP", text="IP")
        conn_tree.heading("Statut", text="Statut")
        conn_tree.heading("Type", text="Type")
        
        conn_tree.column("Appareil", width=150)
        conn_tree.column("IP", width=120)
        conn_tree.column("Statut", width=100)
        conn_tree.column("Type", width=100)
        
        conn_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Remplit la table avec les connexions
        for device in self.devices:
            ip = device[1]
            conn_type = "Local" if ip.startswith("192.168") else "Externe"
            conn_tree.insert("", "end", values=(device[0], ip, device[2], conn_type))
        
        # Boutons de gestion
        button_frame = tk.Frame(conn_window)
        button_frame.pack(pady=10)
        
        ttk.Button(button_frame, text="Actualiser", 
                  command=lambda: self.refresh_connections(conn_tree)).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(button_frame, text="Déconnecter", 
                  command=lambda: self.disconnect_device(conn_tree)).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(button_frame, text="Reconnecter", 
                  command=lambda: self.reconnect_device(conn_tree)).pack(side=tk.LEFT, padx=5)
    
    def refresh_connections(self, tree):
        """Actualise la liste des connexions"""
        for item in tree.get_children():
            tree.delete(item)
        
        # Vérifie le statut de chaque appareil
        for i, device in enumerate(self.devices):
            ip = device[1]
            is_connected = self.ping_device(ip)
            status = "Connecté" if is_connected else "Déconnecté"
            self.devices[i] = (device[0], ip, status)
            self.network_connections[ip] = is_connected
            
            conn_type = "Local" if ip.startswith("192.168") else "Externe"
            tree.insert("", "end", values=(device[0], ip, status, conn_type))
    
    def disconnect_device(self, tree):
        """Déconnecte un appareil sélectionné"""
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Erreur", "Veuillez sélectionner un appareil à déconnecter.")
            return
        
        item = selected[0]
        values = tree.item(item, "values")
        ip = values[1]
        
        # Simulation de déconnexion
        if ip in self.network_connections:
            self.network_connections[ip] = False
            
            # Met à jour la liste des appareils
            for i, device in enumerate(self.devices):
                if device[1] == ip:
                    self.devices[i] = (device[0], ip, "Déconnecté")
                    break
            
            # Met à jour l'arborescence
            tree.item(item, values=(values[0], ip, "Déconnecté", values[3]))
            
            messagebox.showinfo("Succès", f"L'appareil {values[0]} a été déconnecté.")
    
    def reconnect_device(self, tree):
        """Reconnecte un appareil sélectionné"""
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Erreur", "Veuillez sélectionner un appareil à reconnecter.")
            return
        
        item = selected[0]
        values = tree.item(item, "values")
        ip = values[1]
        
        # Simulation de reconnexion
        if self.ping_device(ip):
            self.network_connections[ip] = True
            
            # Met à jour la liste des appareils
            for i, device in enumerate(self.devices):
                if device[1] == ip:
                    self.devices[i] = (device[0], ip, "Connecté")
                    break
            
            # Met à jour l'arborescence
            tree.item(item, values=(values[0], ip, "Connecté", values[3]))
            
            messagebox.showinfo("Succès", f"L'appareil {values[0]} a été reconnecté.")
        else:
            messagebox.showwarning("Erreur", "Impossible de se connecter à l'appareil.")

    def list_services(self):
        """Liste les services et applications sur l'appareil local ou distant"""
        # Crée une nouvelle fenêtre pour afficher les services
        services_window = tk.Toplevel(self.root)
        services_window.title("Services et Applications")
        services_window.geometry("800x500")
        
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
        
        # Ajoute les nouvelles données avec les tags appropriés
        for device in self.devices:
            if device[2] == "Connecté":
                self.devices_table.insert("", "end", values=device, tags=('connected',))
            else:
                self.devices_table.insert("", "end", values=device, tags=('disconnected',))

    def show_about(self):
        """Affiche la boîte de dialogue 'À propos'"""
        messagebox.showinfo("À propos", 
                          "ComputerScanSecurity - Outil complet de sécurité réseau\n\n"
                          "Version 3.0\n\n"
                          "Nouvelles fonctionnalités:\n"
                          "- Gestion avancée des connexions\n"
                          "- Accès aux appareils sans SSH\n"
                          "- Assistant chatbot intégré\n"
                          "- Interface colorée et moderne\n"
                          "- Contrôle complet du réseau")
    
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
            rules_window.geometry("800x600")
            rules_text = scrolledtext.ScrolledText(rules_window, width=100, height=30,
                                                 bg="#ECF0F1", fg="#2C3E50", font=("Consolas", 9))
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
            result_window.geometry("800x600")
            
            notebook = ttk.Notebook(result_window)
            notebook.pack(fill=tk.BOTH, expand=True)
            
            # Onglet Windows Defender
            defender_tab = ttk.Frame(notebook)
            defender_text = scrolledtext.ScrolledText(defender_tab, width=100, height=15,
                                                    bg="#ECF0F1", fg="#2C3E50", font=("Consolas", 9))
            defender_text.pack(fill=tk.BOTH, expand=True)
            defender_text.insert(tk.END, defender_status)
            notebook.add(defender_tab, text="Windows Defender")
            
            # Onglet Pare-feu
            firewall_tab = ttk.Frame(notebook)
            firewall_text = scrolledtext.ScrolledText(firewall_tab, width=100, height=15,
                                                    bg="#ECF0F1", fg="#2C3E50", font=("Consolas", 9))
            firewall_text.pack(fill=tk.BOTH, expand=True)
            firewall_text.insert(tk.END, firewall_status)
            notebook.add(firewall_tab, text="Pare-feu")
            
            # Onglet Services
            services_tab = ttk.Frame(notebook)
            services_text = scrolledtext.ScrolledText(services_tab, width=100, height=15,
                                                    bg="#ECF0F1", fg="#2C3E50", font=("Consolas", 9))
            services_text.pack(fill=tk.BOTH, expand=True)
            services_text.insert(tk.END, services_status)
            notebook.add(services_tab, text="Services")
            
        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible d'effectuer la vérification rapide: {str(e)}")

# Point d'entrée principal
if __name__ == "__main__":
    root = tk.Tk()
    app = Eyes(root)
    root.mainloop()
os .system("pause")   