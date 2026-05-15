
import os
import subprocess
import ipaddress
import paramiko
import tkinter as tk
from tkinter import messagebox, ttk, simpledialog, scrolledtext, filedialog
import psutil
import socket
import time
import json
import threading
import platform
import ctypes
import webbrowser
import hashlib
import random
from datetime import datetime
import nmap  # Pour le scan réseau amélioré

class NetworkSecurityPro:
    """Application complète de sécurité réseau avec analyse système et gestion des appareils"""
    
    def __init__(self, root):
        self.root = root
        self.setup_constants()
        self.setup_ui()
        self.check_admin()
        self.setup_chatbot()
        self.devices = []
        self.selected_services_table = None
        
        # Configuration initiale
        self.nm = nmap.PortScanner() if self.check_nmap() else None
    
    def setup_constants(self):
        """Configure les constantes de l'application"""
        self.colors = {
            'background': '#2c3e50',
            'foreground': '#ecf0f1',
            'primary': '#3498db',
            'secondary': '#2980b9',
            'success': '#2ecc71',
            'danger': '#e74c3c',
            'warning': '#f39c12',
            'info': '#1abc9c',
            'dark': '#34495e',
            'light': '#bdc3c7'
        }
        
        self.ssh_timeout = 10  # Timeout pour les connexions SSH
    
    def check_nmap(self):
        """Vérifie si Nmap est installé"""
        try:
            subprocess.run(["nmap", "--version"], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            return True
        except:
            messagebox.showwarning("Nmap non trouvé", 
                                 "Nmap n'est pas installé. Les fonctionnalités de scan réseau seront limitées.")
            return False
    
    def check_admin(self):
        """Vérifie les privilèges administrateur"""
        try:
            if os.name == 'nt' and not ctypes.windll.shell32.IsUserAnAdmin():
                self.show_warning("Privilèges requis", 
                                "Cette application nécessite des droits administrateur.\n"
                                "Veuillez la relancer en tant qu'administrateur.")
                self.root.after(100, self.root.destroy)
                return False
            return True
        except:
            return True
    
    def show_warning(self, title, message):
        """Affiche un message d'avertissement"""
        messagebox.showwarning(title, message)
    
    def run_powershell(self, cmd):
        """Exécute une commande PowerShell de manière sécurisée"""
        try:
            result = subprocess.check_output(
                ["powershell", "-Command", cmd], 
                stderr=subprocess.PIPE, 
                text=True,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            return result.strip()
        except subprocess.CalledProcessError as e:
            return f"Erreur PowerShell: {e.stderr.strip()}"
    
    def setup_ui(self):
        """Configure l'interface utilisateur principale"""
        self.root.title("🔒 Network Security Pro - Outil complet de sécurité réseau")
        self.root.geometry("1200x800")
        self.root.configure(bg=self.colors['background'])
        
        # Configuration du style
        self.setup_styles()
        
        # Notebook (onglets)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Création des onglets
        self.setup_scan_tab()
        self.setup_security_tab()
        self.setup_services_tab()
        self.setup_analysis_tab()
        self.setup_chatbot_tab()
        self.setup_tools_tab()
        
        # Barre de statut
        self.status_bar = ttk.Label(
            self.root, 
            text="Prêt", 
            relief="sunken", 
            anchor="w",
            font=("Segoe UI", 9),
            background=self.colors['dark'],
            foreground=self.colors['foreground']
        )
        self.status_bar.pack(fill="x", side="bottom", ipady=2)
        
        # Menu
        self.setup_menu()
    
    def setup_styles(self):
        """Configure les styles de l'interface"""
        style = ttk.Style()
        style.theme_use("clam")
        
        style.configure(".", 
                      font=("Segoe UI", 10), 
                      background=self.colors['background'], 
                      foreground=self.colors['foreground'])
        
        style.configure("TFrame", background=self.colors['background'])
        style.configure("TLabel", background=self.colors['background'], foreground=self.colors['foreground'])
        style.configure("TButton", padding=6, background=self.colors['primary'], foreground=self.colors['foreground'])
        style.map("TButton", background=[("active", self.colors['secondary'])])
        style.configure("TNotebook", background=self.colors['background'])
        style.configure("TNotebook.Tab", font=("Segoe UI", 10, "bold"), background=self.colors['dark'], foreground=self.colors['foreground'])
        style.map("TNotebook.Tab", background=[("selected", self.colors['primary'])])
        style.configure("TProgressbar", thickness=20, background=self.colors['success'], troughcolor=self.colors['dark'])
        style.configure("Treeview.Heading", font=("Arial", 10, "bold"))
    
    def setup_menu(self):
        """Configure le menu principal"""
        self.menu_bar = tk.Menu(self.root)
        self.root.config(menu=self.menu_bar)
        
        # Menu Fichier
        file_menu = tk.Menu(self.menu_bar, tearoff=0)
        file_menu.add_command(label="Exporter le rapport", command=self.export_report)
        file_menu.add_separator()
        file_menu.add_command(label="Quitter", command=self.root.quit)
        self.menu_bar.add_cascade(label="Fichier", menu=file_menu)
        
        # Menu Aide
        help_menu = tk.Menu(self.menu_bar, tearoff=0)
        help_menu.add_command(label="Aide", command=self.show_help)
        help_menu.add_command(label="À propos", command=self.show_about)
        self.menu_bar.add_cascade(label="Aide", menu=help_menu)
    
    def setup_scan_tab(self):
        """Configure l'onglet de scan réseau"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="🌐 Scan Réseau")
        
        # Contrôles
        controls = ttk.Frame(tab)
        controls.pack(fill="x", padx=10, pady=10)
        
        ttk.Button(controls, text="Scanner le réseau", command=self.scan_network).pack(side="left", padx=5)
        ttk.Button(controls, text="Ajouter un appareil", command=self.add_device).pack(side="left", padx=5)
        ttk.Button(controls, text="Supprimer un appareil", command=self.remove_device).pack(side="left", padx=5)
        
        # Tableau des appareils
        self.devices_table = ttk.Treeview(tab, columns=("Nom", "IP", "MAC", "Fabricant", "OS"), show='headings')
        self.devices_table.heading("Nom", text="Nom")
        self.devices_table.heading("IP", text="IP")
        self.devices_table.heading("MAC", text="MAC")
        self.devices_table.heading("Fabricant", text="Fabricant")
        self.devices_table.heading("OS", text="OS")
        
        for col in ("Nom", "IP", "MAC", "Fabricant", "OS"):
            self.devices_table.column(col, width=120, anchor="w")
        
        scroll = ttk.Scrollbar(tab, orient="vertical", command=self.devices_table.yview)
        self.devices_table.configure(yscrollcommand=scroll.set)
        
        self.devices_table.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
    
    def scan_network(self):
        """Scan le réseau avec plusieurs méthodes"""
        network = simpledialog.askstring("Scanner Réseau", "Entrez l'adresse réseau (ex: 192.168.1.0/24):")
        if not network:
            return
            
        try:
            # Vérification de l'adresse réseau
            ipaddress.ip_network(network)
        except ValueError:
            messagebox.showerror("Erreur", "Adresse réseau invalide")
            return
        
        # Fenêtre de progression
        progress_window = tk.Toplevel(self.root)
        progress_window.title("Scan en cours")
        progress_window.geometry("400x150")
        
        progress_label = tk.Label(progress_window, text="Scan du réseau en cours...")
        progress_label.pack(pady=10)
        
        progress = ttk.Progressbar(progress_window, orient="horizontal", length=300, mode="determinate")
        progress.pack(pady=10)
        
        status_label = tk.Label(progress_window, text="")
        status_label.pack(pady=5)
        
        progress_window.update()
        
        # Thread pour le scan
        def scan_thread():
            try:
                self.devices = []
                
                # Méthode 1: Scan ARP (rapide)
                status_label.config(text="Scan ARP en cours...")
                progress_window.update()
                self.scan_arp(network)
                progress["value"] = 25
                
                # Méthode 2: Scan Nmap (si disponible)
                if self.nm:
                    status_label.config(text="Scan Nmap en cours...")
                    progress_window.update()
                    self.scan_nmap(network)
                    progress["value"] = 50
                
                # Méthode 3: Scan ICMP (ping)
                status_label.config(text="Scan ICMP en cours...")
                progress_window.update()
                self.scan_icmp(network)
                progress["value"] = 75
                
                # Méthode 4: Découverte des ports
                status_label.config(text="Analyse des ports...")
                progress_window.update()
                self.scan_ports()
                progress["value"] = 100
                
                # Mise à jour de l'interface
                self.update_devices_table()
                progress_window.destroy()
                
                messagebox.showinfo("Scan terminé", f"{len(self.devices)} appareils trouvés")
                
            except Exception as e:
                progress_window.destroy()
                messagebox.showerror("Erreur", f"Échec du scan: {str(e)}")
        
        threading.Thread(target=scan_thread, daemon=True).start()
    
    def scan_arp(self, network):
        """Scan du réseau avec ARP"""
        try:
            # Pour Windows
            if os.name == 'nt':
                cmd = f"arp -a"
                result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
                
                for line in result.stdout.splitlines():
                    if "dynamic" in line.lower():
                        parts = line.split()
                        ip = parts[0]
                        mac = parts[1]
                        self.add_device_from_scan(ip, mac)
            
            # Pour Linux
            else:
                cmd = f"arp-scan {network}"
                result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
                
                for line in result.stdout.splitlines():
                    if re.match(r"^\d+\.\d+\.\d+\.\d+", line):
                        parts = line.split()
                        ip = parts[0]
                        mac = parts[1]
                        vendor = " ".join(parts[2:]) if len(parts) > 2 else "Inconnu"
                        self.add_device_from_scan(ip, mac, vendor)
        
        except Exception as e:
            self.add_chat_message(f"Erreur scan ARP: {str(e)}", "error")
    
    def scan_nmap(self, network):
        """Scan du réseau avec Nmap"""
        try:
            self.nm.scan(hosts=network, arguments='-sn')
            
            for host in self.nm.all_hosts():
                if self.nm[host].state() == "up":
                    mac = self.nm[host].get('addresses', {}).get('mac', 'Inconnu')
                    vendor = self.nm[host].get('vendor', {}).get(mac, 'Inconnu')
                    self.add_device_from_scan(host, mac, vendor)
        
        except Exception as e:
            self.add_chat_message(f"Erreur scan Nmap: {str(e)}", "error")
    
    def scan_icmp(self, network):
        """Scan du réseau avec ping"""
        try:
            net = ipaddress.ip_network(network)
            
            for ip in net.hosts():
                ip_str = str(ip)
                if self.ping_device(ip_str):
                    self.add_device_from_scan(ip_str)
        
        except Exception as e:
            self.add_chat_message(f"Erreur scan ICMP: {str(e)}", "error")
    
    def scan_ports(self):
        """Analyse des ports ouverts sur les appareils trouvés"""
        if not self.nm:
            return
            
        try:
            for device in self.devices:
                ip = device[1]  # L'IP est en position 1 dans le tuple
                self.nm.scan(hosts=ip, arguments='-F')  # Scan rapide des ports courants
                
                if ip in self.nm.all_hosts():
                    open_ports = []
                    for proto in self.nm[ip].all_protocols():
                        ports = self.nm[ip][proto].keys()
                        open_ports.extend(ports)
                    
                    if open_ports:
                        device += (f"Ports: {','.join(map(str, open_ports))}",)
        
        except Exception as e:
            self.add_chat_message(f"Erreur scan ports: {str(e)}", "error")
    
    def add_device_from_scan(self, ip, mac="Inconnu", vendor="Inconnu", os_info="Inconnu"):
        """Ajoute un appareil découvert lors du scan"""
        # Vérifie si l'appareil existe déjà
        for device in self.devices:
            if device[1] == ip:  # IP en position 1
                return
                
        # Essaye de résoudre le nom d'hôte
        try:
            hostname = socket.gethostbyaddr(ip)[0]
        except:
            hostname = f"Appareil-{len(self.devices)+1}"
        
        self.devices.append((hostname, ip, mac, vendor, os_info))
    
    def ping_device(self, ip):
        """Vérifie si un appareil répond au ping"""
        param = '-n 1' if os.name == 'nt' else '-c 1'
        command = ['ping', param, '-w', '1', ip]
        return subprocess.call(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE) == 0
    
    def add_device(self):
        """Ajoute un appareil manuellement"""
        name = simpledialog.askstring("Ajouter un appareil", "Nom de l'appareil:")
        ip = simpledialog.askstring("Ajouter un appareil", "Adresse IP:")
        
        if name and ip:
            try:
                # Validation de l'IP
                socket.inet_aton(ip)
                self.devices.append((name, ip, "Manuel", "Inconnu", "Inconnu"))
                self.update_devices_table()
            except socket.error:
                messagebox.showerror("Erreur", "Adresse IP invalide")
    
    def remove_device(self):
        """Supprime un appareil sélectionné"""
        selected = self.devices_table.selection()
        if not selected:
            messagebox.showwarning("Aucune sélection", "Veuillez sélectionner un appareil à supprimer")
            return
            
        confirm = messagebox.askyesno("Confirmation", "Supprimer l'appareil sélectionné?")
        if confirm:
            for item in selected:
                values = self.devices_table.item(item, "values")
                for device in self.devices:
                    if device[1] == values[1]:  # Comparaison par IP
                        self.devices.remove(device)
                        break
                self.devices_table.delete(item)
    
    def update_devices_table(self):
        """Met à jour le tableau des appareils"""
        for row in self.devices_table.get_children():
            self.devices_table.delete(row)
            
        for device in self.devices:
            self.devices_table.insert("", "end", values=device)
    
    def setup_security_tab(self):
        """Configure l'onglet de sécurité"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="🔒 Sécurité")
        
        controls = ttk.Frame(tab)
        controls.pack(fill="x", padx=10, pady=10)
        
        ttk.Button(controls, text="Bloquer un service", command=self.block_service).pack(side="left", padx=5)
        ttk.Button(controls, text="Vérifier le pare-feu", command=self.check_firewall).pack(side="left", padx=5)
        ttk.Button(controls, text="Analyse rapide", command=self.quick_scan).pack(side="left", padx=5)
        
        self.security_text = scrolledtext.ScrolledText(
            tab, 
            wrap=tk.WORD,
            font=("Consolas", 10),
            bg=self.colors['dark'],
            fg=self.colors['foreground']
        )
        self.security_text.pack(fill="both", expand=True, padx=10, pady=10)
    
    def block_service(self):
        """Bloque un service sélectionné"""
        if not self.selected_services_table:
            messagebox.showwarning("Erreur", "Veuillez d'abord lister les services")
            return
            
        selected = self.selected_services_table.selection()
        if not selected:
            messagebox.showwarning("Erreur", "Veuillez sélectionner un service à bloquer")
            return
            
        for item in selected:
            name, pid, _, hostname = self.selected_services_table.item(item, "values")
            
            confirm = messagebox.askyesno("Confirmation", 
                                        f"Bloquer le service {name} (PID: {pid}) sur {hostname}?")
            if not confirm:
                continue
                
            if hostname == socket.gethostname():
                self.block_local_service(name, pid)
            else:
                self.block_remote_service(hostname, name, pid)
    
    def block_local_service(self, name, pid):
        """Bloque un service local"""
        try:
            # Pour Windows
            if os.name == 'nt':
                result = subprocess.run(
                    ["taskkill", "/F", "/PID", pid],
                    capture_output=True,
                    text=True
                )
                if result.returncode == 0:
                    messagebox.showinfo("Succès", f"Service {name} bloqué")
                else:
                    messagebox.showerror("Erreur", f"Échec: {result.stderr}")
            
            # Pour Linux
            else:
                result = subprocess.run(
                    ["kill", "-9", pid],
                    capture_output=True,
                    text=True
                )
                if result.returncode == 0:
                    messagebox.showinfo("Succès", f"Service {name} bloqué")
                else:
                    messagebox.showerror("Erreur", f"Échec: {result.stderr}")
        
        except Exception as e:
            messagebox.showerror("Erreur", f"Exception: {str(e)}")
    
    def block_remote_service(self, hostname, name, pid):
        """Bloque un service distant via SSH"""
        ip = simpledialog.askstring("SSH", f"Adresse IP de {hostname}:")
        if not ip:
            return
            
        username = simpledialog.askstring("SSH", "Nom d'utilisateur:", initialvalue="root")
        password = simpledialog.askstring("SSH", "Mot de passe:", show="*")
        
        try:
            ssh = paramiko.SSHClient()
            ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            ssh.connect(ip, username=username, password=password, timeout=self.ssh_timeout)
            
            stdin, stdout, stderr = ssh.exec_command(f"kill -9 {pid}")
            exit_status = stdout.channel.recv_exit_status()
            
            if exit_status == 0:
                messagebox.showinfo("Succès", f"Service {name} bloqué sur {hostname}")
            else:
                messagebox.showerror("Erreur", f"Échec: {stderr.read().decode()}")
            
            ssh.close()
        
        except Exception as e:
            messagebox.showerror("Erreur SSH", f"Connexion échouée: {str(e)}")
    
    def check_firewall(self):
        """Vérifie les règles du pare-feu"""
        self.security_text.delete(1.0, tk.END)
        
        if os.name == 'nt':
            result = self.run_powershell("Get-NetFirewallProfile | Select-Object Name,Enabled | Format-Table")
            self.security_text.insert(tk.END, "État du pare-feu:\n" + result)
        else:
            result = subprocess.run(["sudo", "ufw", "status"], capture_output=True, text=True)
            self.security_text.insert(tk.END, "État du pare-feu:\n" + result.stdout)
    
    def quick_scan(self):
        """Effectue une analyse rapide de sécurité"""
        self.security_text.delete(1.0, tk.END)
        self.security_text.insert(tk.END, "=== ANALYSE RAPIDE DE SÉCURITÉ ===\n\n")
        
        checks = [
            ("Système", self.get_system_info),
            ("Antivirus", self.get_antivirus_status),
            ("Pare-feu", self.get_firewall_status),
            ("Utilisateurs", self.get_user_accounts),
            ("Services", self.get_sensitive_services),
            ("Ports", self.get_open_ports)
        ]
        
        for name, func in checks:
            self.security_text.insert(tk.END, f"\n[{name.upper()}]\n")
            try:
                result = func()
                self.security_text.insert(tk.END, str(result) + "\n")
            except Exception as e:
                self.security_text.insert(tk.END, f"Erreur: {str(e)}\n")
    
    def get_system_info(self):
        """Récupère les informations système"""
        return {
            "OS": platform.platform(),
            "Hostname": socket.gethostname(),
            "IP": socket.gethostbyname(socket.gethostname()),
            "CPU": f"{psutil.cpu_count()} cores",
            "RAM": f"{round(psutil.virtual_memory().total) / (1024**3), 2} GB"
        }
    
    def get_antivirus_status(self):
        """Récupère l'état de l'antivirus"""
        if os.name == 'nt':
            return self.run_powershell("Get-MpComputerStatus | Select-Object * | Format-List")
        return "Non disponible sur ce système"
    
    def get_firewall_status(self):
        """Récupère l'état du pare-feu"""
        if os.name == 'nt':
            return self.run_powershell("Get-NetFirewallProfile | Select-Object Name,Enabled | Format-Table")
        return subprocess.run(["sudo", "ufw", "status"], capture_output=True, text=True).stdout
    
    def get_user_accounts(self):
        """Récupère les comptes utilisateurs"""
        if os.name == 'nt':
            return self.run_powershell("Get-LocalUser | Select-Object Name,Enabled,LastLogon | Format-Table")
        return subprocess.run(["cat", "/etc/passwd"], capture_output=True, text=True).stdout
    
    def get_sensitive_services(self):
        """Récupère les services sensibles"""
        sensitive = ["ssh", "rdp", "telnet", "ftp", "vnc"]
        
        if os.name == 'nt':
            cmd = "Get-Service | Where-Object { " + " -or ".join([f"$_.Name -like '*{s}*'" for s in sensitive]) + " } | Select-Object Name,Status | Format-Table"
            return self.run_powershell(cmd)
        
        result = ""
        for s in sensitive:
            output = subprocess.run(["systemctl", "status", s], capture_output=True, text=True)
            result += f"{s}:\n{output.stdout}\n"
        return result
    
    def get_open_ports(self):
        """Récupère les ports ouverts"""
        if self.nm:
            self.nm.scan('127.0.0.1', '20-443')
            return json.dumps(self.nm['127.0.0.1'].get('tcp', {}), indent=2)
        
        if os.name == 'nt':
            return self.run_powershell("Get-NetTCPConnection -State Listen | Select-Object LocalAddress,LocalPort | Format-Table")
        
        return subprocess.run(["ss", "-tuln"], capture_output=True, text=True).stdout
    
    def setup_services_tab(self):
        """Configure l'onglet des services"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="🛠️ Services")
        
        controls = ttk.Frame(tab)
        controls.pack(fill="x", padx=10, pady=10)
        
        ttk.Button(controls, text="Lister les services", command=self.list_services).pack(side="left", padx=5)
        ttk.Button(controls, text="Arrêter un service", command=self.stop_service).pack(side="left", padx=5)
        ttk.Button(controls, text="Redémarrer un service", command=self.restart_service).pack(side="left", padx=5)
        
        self.services_table = ttk.Treeview(tab, columns=("Nom", "PID", "Statut", "Description"), show='headings')
        self.services_table.heading("Nom", text="Nom")
        self.services_table.heading("PID", text="PID")
        self.services_table.heading("Statut", text="Statut")
        self.services_table.heading("Description", text="Description")
        
        for col in ("Nom", "PID", "Statut", "Description"):
            self.services_table.column(col, width=150, anchor="w")
        
        scroll = ttk.Scrollbar(tab, orient="vertical", command=self.services_table.yview)
        self.services_table.configure(yscrollcommand=scroll.set)
        
        self.services_table.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        
        self.selected_services_table = self.services_table
    
    def list_services(self):
        """Liste les services en cours d'exécution"""
        for row in self.services_table.get_children():
            self.services_table.delete(row)
            
        try:
            if os.name == 'nt':
                cmd = "Get-Process | Where-Object { $_.MainWindowTitle -eq '' } | Select-Object Name,Id,Responding,Description | ConvertTo-Json"
                result = self.run_powershell(cmd)
                
                try:
                    services = json.loads(result)
                    for s in services:
                        self.services_table.insert("", "end", values=(
                            s.get('Name', 'N/A'),
                            s.get('Id', 'N/A'),
                            'Répond' if s.get('Responding', False) else 'Bloqué',
                            s.get('Description', 'N/A')
                        ))
                except json.JSONDecodeError:
                    self.services_table.insert("", "end", values=("Erreur", "", "", result))
            
            else:
                result = subprocess.run(["ps", "aux"], capture_output=True, text=True)
                for line in result.stdout.splitlines()[1:11]:  # 10 premiers seulement
                    parts = line.split(maxsplit=10)
                    self.services_table.insert("", "end", values=(
                        parts[10] if len(parts) > 10 else 'N/A',
                        parts[1],
                        'Actif',
                        parts[0]
                    ))
        
        except Exception as e:
            self.services_table.insert("", "end", values=("Erreur", "", "", str(e)))
    
    def stop_service(self):
        """Arrête un service sélectionné"""
        selected = self.services_table.selection()
        if not selected:
            messagebox.showwarning("Erreur", "Veuillez sélectionner un service")
            return
            
        for item in selected:
            name, pid, _, _ = self.services_table.item(item, "values")
            
            confirm = messagebox.askyesno("Confirmation", f"Arrêter le service {name} (PID: {pid})?")
            if not confirm:
                continue
                
            try:
                if os.name == 'nt':
                    subprocess.run(["taskkill", "/F", "/PID", pid], check=True)
                else:
                    subprocess.run(["kill", "-9", pid], check=True)
                
                self.services_table.item(item, values=(name, pid, "Arrêté", "Arrêté manuellement"))
            except Exception as e:
                messagebox.showerror("Erreur", f"Échec: {str(e)}")
    
    def restart_service(self):
        """Redémarre un service sélectionné"""
        selected = self.services_table.selection()
        if not selected:
            messagebox.showwarning("Erreur", "Veuillez sélectionner un service")
            return
            
        for item in selected:
            name, pid, _, _ = self.services_table.item(item, "values")
            
            confirm = messagebox.askyesno("Confirmation", f"Redémarrer le service {name} (PID: {pid})?")
            if not confirm:
                continue
                
            try:
                if os.name == 'nt':
                    subprocess.run(["taskkill", "/F", "/PID", pid], check=True)
                    # On suppose que le service redémarre automatiquement
                else:
                    subprocess.run(["systemctl", "restart", name], check=True)
                
                self.services_table.item(item, values=(name, pid, "Redémarrage", "En cours..."))
            except Exception as e:
                messagebox.showerror("Erreur", f"Échec: {str(e)}")
    
    def setup_analysis_tab(self):
        """Configure l'onglet d'analyse"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="📊 Analyse")
        
        controls = ttk.Frame(tab)
        controls.pack(fill="x", padx=10, pady=10)
        
        ttk.Button(controls, text="Analyser le système", command=self.full_analysis).pack(side="left", padx=5)
        ttk.Button(controls, text="Exporter le rapport", command=self.export_report).pack(side="left", padx=5)
        
        self.progress = ttk.Progressbar(
            controls,
            orient="horizontal",
            length=300,
            mode="determinate"
        )
        self.progress.pack(side="left", padx=5, fill="x", expand=True)
        
        self.analysis_text = scrolledtext.ScrolledText(
            tab,
            wrap=tk.WORD,
            font=("Consolas", 10),
            bg=self.colors['dark'],
            fg=self.colors['foreground']
        )
        self.analysis_text.pack(fill="both", expand=True, padx=10, pady=10)
    
    def full_analysis(self):
        """Effectue une analyse complète du système"""
        def analysis_thread():
            try:
                steps = [
                    ("Récupération des informations système", self.get_system_info),
                    ("Analyse de l'antivirus", self.get_antivirus_status),
                    ("Vérification du pare-feu", self.get_firewall_status),
                    ("Audit des utilisateurs", self.get_user_accounts),
                    ("Vérification des services", self.get_sensitive_services),
                    ("Analyse des ports", self.get_open_ports),
                    ("Vérification des mises à jour", self.check_updates),
                    ("Analyse des vulnérabilités", self.check_vulnerabilities)
                ]
                
                self.progress["maximum"] = len(steps)
                self.analysis_text.delete(1.0, tk.END)
                
                results = {}
                for i, (name, func) in enumerate(steps):
                    self.progress["value"] = i + 1
                    self.status_bar["text"] = f"Analyse en cours: {name}"
                    self.root.update()
                    
                    try:
                        result = func()
                        results[name] = result
                        self.analysis_text.insert(tk.END, f"\n=== {name.upper()} ===\n{result}\n")
                    except Exception as e:
                        results[name] = f"Erreur: {str(e)}"
                        self.analysis_text.insert(tk.END, f"\n=== {name.upper()} ===\nErreur: {str(e)}\n")
                
                self.status_bar["text"] = "Analyse terminée"
                self.report_data = results
                messagebox.showinfo("Succès", "Analyse complète terminée")
                
            except Exception as e:
                self.status_bar["text"] = "Erreur d'analyse"
                messagebox.showerror("Erreur", f"Échec de l'analyse: {str(e)}")
        
        threading.Thread(target=analysis_thread, daemon=True).start()
    
    def check_updates(self):
        """Vérifie les mises à jour disponibles"""
        if os.name == 'nt':
            return self.run_powershell(
                "(New-Object -ComObject Microsoft.Update.Session).CreateUpdateSearcher().Search('IsInstalled=0').Updates | "
                "Select-Object Title | Format-Table"
            )
        
        if platform.system() == 'Linux':
            if os.path.exists('/usr/bin/apt'):
                return subprocess.run(
                    ["sudo", "apt", "list", "--upgradable"],
                    capture_output=True,
                    text=True
                ).stdout
            elif os.path.exists('/usr/bin/yum'):
                return subprocess.run(
                    ["sudo", "yum", "check-update"],
                    capture_output=True,
                    text=True
                ).stdout
        
        return "Non disponible sur ce système"
    
    def check_vulnerabilities(self):
        """Vérifie les vulnérabilités courantes"""
        checks = []
        
        # Vérification SMBv1 (Windows)
        if os.name == 'nt':
            smb = self.run_powershell(
                "Get-WindowsOptionalFeature -Online -FeatureName SMB1Protocol | "
                "Select-Object State | Format-Table -HideTableHeaders"
            )
            checks.append(f"SMBv1: {'Activé' if 'Enabled' in smb else 'Désactivé'}")
        
        # Vérification SSH root login (Linux)
        if platform.system() == 'Linux' and os.path.exists('/etc/ssh/sshd_config'):
            with open('/etc/ssh/sshd_config') as f:
                ssh_config = f.read()
                permit_root = "PermitRootLogin yes" in ssh_config
                checks.append(f"SSH root login: {'Activé' if permit_root else 'Désactivé'}")
        
        # Vérification des ports sensibles ouverts
        if self.nm:
            self.nm.scan('127.0.0.1', '21,22,23,3389,5900')
            open_ports = [] 