import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import subprocess
import platform
import os
import ctypes
import datetime
import threading
import socket
import psutil
import webbrowser
import json
import requests
from datetime import datetime
import hashlib
import random

class SecurityAuditorPro:
    def __init__(self, root):
        self.root = root
        self.setup_colors()
        self.setup_ui()
        self.check_admin()
        self.setup_chatbot()
        
    def setup_colors(self):
        """Configure les couleurs de l'interface"""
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
    
    def get_system_security_status(self):
        """Récupère l'état complet de la sécurité du système"""
        return {
            "Système": self.get_system_info,
            "Antivirus": self.get_antivirus_info,
            "Pare-feu": self.get_firewall_status,
            "Services sensibles": self.get_sensitive_services,
            "Mises à jour": self.get_update_status,
            "Réseau": self.get_network_security,
            "Disques": self.get_disk_security,
            "Utilisateurs": self.get_user_accounts,
            "Politiques d'audit": self.get_audit_policies,
            "Logiciels installés": self.get_installed_software,
            "Processus suspects": self.get_suspicious_processes,
            "Ports ouverts": self.get_open_ports,
            "GPO appliquées": self.get_gpo_applied,
            "Paramètres de sécurité": self.get_windows_security_settings,
            "Vulnérabilités connues": self.check_known_vulnerabilities,
            "Hashes des fichiers sensibles": self.get_sensitive_file_hashes
        }
    
    def get_system_info(self):
        """Récupère les informations système"""
        try:
            sys_info = {
                "Système d'exploitation": f"{platform.system()} {platform.release()}",
                "Version": platform.version(),
                "Architecture": platform.architecture()[0],
                "Nom de la machine": platform.node(),
                "Processeur": platform.processor(),
                "Mémoire totale": f"{round(psutil.virtual_memory().total / (1024**3), 2)} Go",
                "Temps de fonctionnement": str(datetime.now() - datetime.fromtimestamp(psutil.boot_time())),
                "Disques": [f"{disk.device} ({disk.fstype}) {round(psutil.disk_usage(disk.mountpoint).total / (1024**3), 2)} Go" 
                           for disk in psutil.disk_partitions() if hasattr(disk, 'mountpoint')]
            }
            return json.dumps(sys_info, indent=2, ensure_ascii=False)
        except Exception as e:
            return f"Erreur lors de la récupération des infos système: {str(e)}"
    
    def get_antivirus_info(self):
        """Récupère les informations de l'antivirus"""
        return self.run_powershell("Get-MpComputerStatus | Select-Object * | ConvertTo-Json -Depth 2")
    
    def get_firewall_status(self):
        """Vérifie l'état du pare-feu"""
        return self.run_powershell(
            "Get-NetFirewallProfile | Select-Object Name,Enabled,DefaultInboundAction,DefaultOutboundAction | ConvertTo-Json"
        )
    
    def get_sensitive_services(self):
        """Liste les services sensibles"""
        sensitive_services = [
            "RemoteRegistry", "WinRM", "TermService", 
            "SSHD", "FTPSVC", "SQLSERVERAGENT"
        ]
        return self.run_powershell(
            f"Get-Service | Where-Object {{ $_.Name -in {sensitive_services} }} | "
            "Select-Object Name,DisplayName,Status,StartType | ConvertTo-Json"
        )
    
    def get_update_status(self):
        """Vérifie les mises à jour disponibles"""
        return self.run_powershell(
            "(New-Object -ComObject Microsoft.Update.Session).CreateUpdateSearcher().Search('IsInstalled=0').Updates | "
            "Select-Object Title,Description | ConvertTo-Json"
        )
    
    def get_network_security(self):
        """Analyse la configuration réseau"""
        return self.run_powershell(
            "Get-NetConnectionProfile | Select-Object Name,InterfaceAlias,NetworkCategory,IPv4Connectivity | ConvertTo-Json"
        )
    
    def get_disk_security(self):
        """Vérifie la sécurité des disques"""
        try:
            disks = []
            for partition in psutil.disk_partitions():
                try:
                    usage = psutil.disk_usage(partition.mountpoint)
                    disks.append({
                        "device": partition.device,
                        "mountpoint": partition.mountpoint,
                        "fstype": partition.fstype,
                        "total_size": f"{round(usage.total / (1024**3), 2)} Go",
                        "used": f"{round(usage.used / (1024**3), 2)} Go",
                        "free": f"{round(usage.free / (1024**3), 2)} Go",
                        "percent_used": f"{usage.percent}%"
                    })
                except:
                    continue
            return json.dumps(disks, indent=2)
        except Exception as e:
            return f"Erreur lors de l'analyse des disques: {str(e)}"
    
    def get_user_accounts(self):
        """Audite les comptes utilisateurs"""
        return self.run_powershell(
            "Get-LocalUser | Select-Object Name,Enabled,LastLogon,PasswordRequired,PasswordChangeable | ConvertTo-Json"
        )
    
    def get_audit_policies(self):
        """Récupère les politiques d'audit"""
        return self.run_powershell("auditpol /get /category:* | Out-String")
    
    def get_installed_software(self):
        """Liste les logiciels installés"""
        return self.run_powershell(
            "Get-ItemProperty HKLM:\\Software\\Wow6432Node\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\* | "
            "Select-Object DisplayName,DisplayVersion,Publisher,InstallDate | ConvertTo-Json"
        )
    
    def get_suspicious_processes(self):
        """Détecte les processus suspects"""
        return self.run_powershell(
            "Get-Process | Where-Object { $_.CPU -gt 50 -or $_.WorkingSet -gt 500MB } | "
            "Select-Object Name,CPU,WorkingSet,Path | ConvertTo-Json"
        )
    
    def get_open_ports(self):
        """Liste les ports ouverts"""
        return self.run_powershell(
            "Get-NetTCPConnection -State Listen | Select-Object LocalAddress,LocalPort,OwningProcess | "
            "Group-Object LocalPort | Select-Object Count,Name,@{Name='Process';Expression={($_.Group | Select-Object -First 1).OwningProcess}} | ConvertTo-Json"
        )
    
    def get_gpo_applied(self):
        """Récupère les GPO appliquées"""
        return self.run_powershell("gpresult /R | Out-String")
    
    def get_windows_security_settings(self):
        """Vérifie les paramètres de sécurité Windows"""
        return self.run_powershell(
            "Get-ItemProperty HKLM:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Policies\\System | "
            "Select-Object * | ConvertTo-Json"
        )
    
    def check_known_vulnerabilities(self):
        """Vérifie les vulnérabilités connues"""
        try:
            vuln_check = {
                "SMBv1": self.run_powershell(
                    "Get-WindowsOptionalFeature -Online -FeatureName smb1protocol | Select-Object State | ConvertTo-Json"
                ),
                "PowerShell v2": self.run_powershell(
                    "Get-WindowsOptionalFeature -Online -FeatureName MicrosoftWindowsPowerShellV2 | Select-Object State | ConvertTo-Json"
                )
            }
            return json.dumps(vuln_check, indent=2)
        except Exception as e:
            return f"Erreur lors de la vérification des vulnérabilités: {str(e)}"
    
    def get_sensitive_file_hashes(self):
        """Calcule les hash des fichiers sensibles"""
        sensitive_files = [
            "C:\\Windows\\System32\\drivers\\etc\\hosts",
            "C:\\Windows\\System32\\cmd.exe",
            "C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe"
        ]
        
        hashes = {}
        for file in sensitive_files:
            if os.path.exists(file):
                try:
                    with open(file, "rb") as f:
                        file_hash = hashlib.sha256(f.read()).hexdigest()
                        hashes[file] = file_hash
                except Exception as e:
                    hashes[file] = f"Erreur: {str(e)}"
        
        return json.dumps(hashes, indent=2)
    
    def generate_report(self, data):
        """Génère un rapport complet"""
        report = "=== RAPPORT DE SÉCURITÉ COMPLET ===\n\n"
        for category, content in data.items():
            report += f"[{category.upper()}]\n{content}\n\n"
        
        now = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = f"security_audit_report_{now}.json"
        
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        return report, filename
    
    def save_custom_report(self, data):
        """Sauvegarde un rapport personnalisé"""
        file = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON", "*.json"), ("Texte", "*.txt"), ("Tous", "*.*")],
            title="Enregistrer le rapport"
        )
        if file:
            with open(file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            self.add_chat_message(f"Rapport sauvegardé: {file}", "success")
    
    def threaded_analysis(self):
        """Exécute l'analyse dans un thread séparé"""
        try:
            analyses = self.get_system_security_status()
            self.progress["maximum"] = len(analyses)
            self.progress["value"] = 0
            self.result_text.delete("1.0", tk.END)
            self.add_chat_message("Début de l'analyse de sécurité...", "system")
            
            results = {}
            for i, (name, func) in enumerate(analyses.items()):
                self.add_chat_message(f"Analyse en cours: {name}...", "system")
                results[name] = func()
                self.progress["value"] = i + 1
                self.root.update_idletasks()
            
            report, filename = self.generate_report(results)
            self.result_text.insert(tk.END, report)
            
            self.add_chat_message(
                f"Analyse terminée. Rapport sauvegardé: {filename}\n"
                "Vous pouvez exporter ce rapport via le menu 'Rapport'", 
                "success"
            )
            
        except Exception as e:
            self.add_chat_message(f"Erreur lors de l'analyse: {str(e)}", "error")
            self.show_warning("Erreur", f"Une erreur est survenue:\n{str(e)}")
    
    def run_analysis(self):
        """Lance l'analyse"""
        if not self.check_admin():
            return
        threading.Thread(target=self.threaded_analysis, daemon=True).start()
    
    def setup_chatbot(self):
        """Configure le chatbot amélioré"""
        self.chat_responses = {
            "aide": "Je peux vous aider avec:\n"
                   "- 'analyse': Lancer un audit complet\n"
                   "- 'rapport': Générer un rapport\n"
                   "- 'ports': Vérifier les ports ouverts\n"
                   "- 'processus': Lister les processus\n"
                   "- 'mises à jour': Vérifier les MAJ disponibles\n"
                   "- 'système': Infos système\n"
                   "- 'antivirus': État de l'antivirus\n"
                   "- 'pare-feu': État du pare-feu\n"
                   "- 'quitter': Fermer l'application",
            
            "analyse": "Lancement de l'analyse de sécurité...",
            "rapport": "Génération du rapport en cours...",
            "ports": "Voici la liste des ports ouverts:\n" + self.get_open_ports(),
            "processus": "Liste des processus suspects:\n" + self.get_suspicious_processes(),
            "mises à jour": "Vérification des mises à jour...\n" + self.get_update_status(),
            "bonjour": "Bonjour! Comment puis-je vous aider?",
            "merci": "Je vous en prie! D'autres questions?",
            "système": "Informations système:\n" + self.get_system_info(),
            "antivirus": "État de l'antivirus:\n" + self.get_antivirus_info(),
            "pare-feu": "État du pare-feu:\n" + self.get_firewall_status(),
            "quitter": "Fermeture de l'application...",
            "salut": random.choice(["Bonjour !", "Salut !", "Hello !"]),
            "ça va": random.choice(["Je vais bien, merci !", "Très bien, et vous ?", "Parfait !"]),
            "heure": f"Il est actuellement {datetime.now().strftime('%H:%M')}",
            "date": f"Nous sommes le {datetime.now().strftime('%d/%m/%Y')}",
            "aide-moi": "Bien sûr ! Dites-moi ce qui vous préoccupe ou tapez 'aide' pour voir les options disponibles."
        }
    
    def add_chat_message(self, message, msg_type="bot"):
        """Ajoute un message au chat"""
        self.chat_history.configure(state='normal')
        self.chat_history.insert(tk.END, f"{message}\n", msg_type)
        self.chat_history.configure(state='disabled')
        self.chat_history.see(tk.END)
    
    def send_chat_message(self, event=None):
        """Gère l'envoi des messages du chat"""
        message = self.chat_entry.get().strip()
        if not message:
            return
        
        self.add_chat_message(f"Vous: {message}", "user")
        self.chat_entry.delete(0, tk.END)
        
        message_lower = message.lower()
        response = None
        
        # Recherche une réponse appropriée
        for key in self.chat_responses:
            if key in message_lower:
                response = self.chat_responses[key]
                break
        
        if not response:
            response = "Je n'ai pas compris. Tapez 'aide' pour voir les options disponibles."
        
        self.add_chat_message(f"Assistant: {response}", "bot")
        
        # Actions spéciales
        if "analyse" in message_lower:
            self.run_analysis()
        elif "rapport" in message_lower:
            self.save_custom_report(self.get_system_security_status())
        elif "quitter" in message_lower:
            self.root.after(1000, self.root.destroy)
    
    def setup_ui(self):
        """Configure l'interface utilisateur"""
        self.root.title("🛡️ Security Auditor Pro - Édition Entreprise")
        self.root.geometry("1200x800")
        self.root.configure(bg=self.colors['background'])
        
        # Style
        style = ttk.Style()
        style.theme_use("clam")
        
        # Configuration des styles
        style.configure(".", 
                       font=("Segoe UI", 10), 
                       background=self.colors['background'], 
                       foreground=self.colors['foreground'])
        
        style.configure("TFrame", 
                       background=self.colors['background'])
        
        style.configure("TLabel", 
                       background=self.colors['background'], 
                       foreground=self.colors['foreground'])
        
        style.configure("TButton", 
                       padding=6, 
                       background=self.colors['primary'], 
                       foreground=self.colors['foreground'])
        
        style.map("TButton", 
                 background=[("active", self.colors['secondary'])])
        
        style.configure("TNotebook", 
                       background=self.colors['background'])
        
        style.configure("TNotebook.Tab", 
                       font=("Segoe UI", 10, "bold"), 
                       background=self.colors['dark'], 
                       foreground=self.colors['foreground'])
        
        style.map("TNotebook.Tab", 
                 background=[("selected", self.colors['primary'])])
        
        style.configure("TProgressbar", 
                       thickness=20, 
                       background=self.colors['success'], 
                       troughcolor=self.colors['dark'])
        
        # Notebook (onglets)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Onglet Analyse
        self.setup_analysis_tab()
        
        # Onglet Chatbot
        self.setup_chatbot_tab()
        
        # Onglet Outils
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
    
    def setup_analysis_tab(self):
        """Configure l'onglet d'analyse"""
        analysis_frame = ttk.Frame(self.notebook)
        self.notebook.add(analysis_frame, text="🔍 Analyse")
        
        # En-tête
        header = ttk.Label(
            analysis_frame, 
            text="Security Auditor Pro", 
            font=("Segoe UI", 16, "bold"),
            foreground=self.colors['primary']
        )
        header.pack(pady=10)
        
        # Contrôles
        controls_frame = ttk.Frame(analysis_frame)
        controls_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Button(
            controls_frame, 
            text="▶ Lancer l'analyse complète", 
            command=self.run_analysis,
            style="TButton"
        ).pack(side="left", padx=5)
        
        ttk.Button(
            controls_frame, 
            text="📊 Exporter le rapport", 
            command=lambda: self.save_custom_report(self.get_system_security_status()),
            style="TButton"
        ).pack(side="left", padx=5)
        
        ttk.Button(
            controls_frame, 
            text="🆘 Aide", 
            command=self.show_help,
            style="TButton"
        ).pack(side="right", padx=5)
        
        # Barre de progression
        self.progress = ttk.Progressbar(
            analysis_frame, 
            orient="horizontal", 
            length=600, 
            mode="determinate",
            style="TProgressbar"
        )
        self.progress.pack(fill="x", padx=10, pady=5)
        
        # Résultats
        self.result_text = scrolledtext.ScrolledText(
            analysis_frame, 
            height=20, 
            width=120, 
            font=("Consolas", 9), 
            wrap=tk.WORD,
            bg=self.colors['dark'],
            fg=self.colors['foreground'],
            insertbackground=self.colors['foreground']
        )
        self.result_text.pack(fill="both", expand=True, padx=10, pady=10)
    
    def setup_chatbot_tab(self):
        """Configure l'onglet du chatbot"""
        chat_frame = ttk.Frame(self.notebook)
        self.notebook.add(chat_frame, text="💬 Assistant")
        
        # Historique du chat
        self.chat_history = scrolledtext.ScrolledText(
            chat_frame, 
            height=20, 
            width=120, 
            font=("Segoe UI", 10), 
            wrap=tk.WORD,
            state="disabled",
            bg=self.colors['dark'],
            fg=self.colors['foreground'],
            insertbackground=self.colors['foreground']
        )
        self.chat_history.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Configuration des tags pour le chat
        self.chat_history.tag_config("user", foreground=self.colors['primary'])
        self.chat_history.tag_config("bot", foreground=self.colors['success'])
        self.chat_history.tag_config("system", foreground=self.colors['light'])
        self.chat_history.tag_config("error", foreground=self.colors['danger'])
        self.chat_history.tag_config("success", foreground=self.colors['info'])
        
        self.add_chat_message("Assistant de sécurité: Bonjour! Tapez 'aide' pour les options.", "bot")
        
        # Entrée de message
        input_frame = ttk.Frame(chat_frame)
        input_frame.pack(fill="x", padx=10, pady=5)
        
        self.chat_entry = ttk.Entry(
            input_frame, 
            font=("Segoe UI", 10)
        )
        self.chat_entry.pack(side="left", fill="x", expand=True, padx=5)
        self.chat_entry.bind("<Return>", self.send_chat_message)
        
        ttk.Button(
            input_frame, 
            text="Envoyer", 
            command=self.send_chat_message,
            style="TButton"
        ).pack(side="right", padx=5)
    
    def setup_tools_tab(self):
        """Configure l'onglet des outils"""
        tools_frame = ttk.Frame(self.notebook)
        self.notebook.add(tools_frame, text="🛠️ Outils")
        
        # Outils de sécurité
        tools = [
            ("🔎 Vérifier les ports", self.get_open_ports),
            ("📊 Analyser les processus", self.get_suspicious_processes),
            ("🔄 Vérifier les MAJ", self.get_update_status),
            ("📝 Audit des politiques", self.get_audit_policies),
            ("🏛️ GPO appliquées", self.get_gpo_applied),
            ("🔐 Paramètres de sécurité", self.get_windows_security_settings),
            ("📁 Hashes des fichiers", self.get_sensitive_file_hashes),
            ("⚠ Vulnérabilités", self.check_known_vulnerabilities)
        ]
        
        for i, (name, cmd) in enumerate(tools):
            btn = ttk.Button(
                tools_frame, 
                text=name, 
                command=lambda c=cmd: self.result_text.insert(tk.END, f"\n=== {c.__doc__} ===\n{c()}\n"),
                style="TButton"
            )
            btn.grid(row=i//3, column=i%3, padx=5, pady=5, sticky="ew")
    
    def show_help(self):
        """Affiche l'aide"""
        help_text = (
            "Security Auditor Pro - Aide\n\n"
            "1. Onglet 'Analyse':\n"
            "   - Lancez une analyse complète du système\n"
            "   - Exportez les résultats dans un rapport\n\n"
            "2. Onglet 'Assistant':\n"
            "   - Interagissez avec l'assistant vocal\n"
            "   - Demandez des analyses spécifiques\n\n"
            "3. Onglet 'Outils':\n"
            "   - Accédez à des outils de sécurité spécifiques\n\n"
            "Pour toute question, utilisez le chatbot ou consultez la documentation."
        )
        messagebox.showinfo("Aide", help_text)

if __name__ == "__main__":
    root = tk.Tk()
    app = SecurityAuditorPro(root)
    root.mainloop()