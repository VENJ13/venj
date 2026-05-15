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
from datetime import datetime

# Vérifie si l'utilisateur est administrateur
def check_admin():
    if not ctypes.windll.shell32.IsUserAnAdmin():
        messagebox.showwarning("Permissions", "Cette application nécessite des privilèges administrateur.\nVeuillez relancer en tant qu'administrateur.")
        return False
    return True

# Exécute une commande PowerShell avec gestion des erreurs
def run_powershell(cmd):
    try:
        result = subprocess.check_output(["powershell", "-Command", cmd], 
                                        stderr=subprocess.PIPE, 
                                        text=True,
                                        creationflags=subprocess.CREATE_NO_WINDOW)
        return result.strip()
    except subprocess.CalledProcessError as e:
        return f"Erreur PowerShell: {e.stderr.strip()}"

# Fonctions d'analyse avancées
def get_system_security_status():
    analyses = {
        "Système": get_system_info(),
        "Antivirus": get_antivirus_info(),
        "Pare-feu": get_firewall_status(),
        "Services": get_sensitive_services(),
        "Mises à jour": get_update_status(),
        "Réseau": get_network_security(),
        "Disque": get_disk_security(),
        "Utilisateurs": get_user_accounts(),
        "Audit": get_audit_policies(),
        "Logiciels": get_installed_software(),
        "Processus": get_suspicious_processes(),
        "Ports": get_open_ports(),
        "GPO": get_gpo_applied(),
        "Sécurité Windows": get_windows_security_settings()
    }
    return analyses

def get_system_info():
    sys_info = {
        "OS": f"{platform.system()} {platform.release()}",
        "Version": platform.version(),
        "Architecture": platform.architecture()[0],
        "Machine": platform.node(),
        "Processeur": platform.processor(),
        "Mémoire": f"{round(psutil.virtual_memory().total / (1024**3), 2)} Go",
        "Uptime": str(datetime.datetime.now() - datetime.datetime.fromtimestamp(psutil.boot_time())),
        "Disques": [f"{disk.device} ({disk.fstype}) {round(disk.total / (1024**3), 2)} Go" 
                   for disk in psutil.disk_partitions()]
    }
    return json.dumps(sys_info, indent=2)

def get_antivirus_info():
    return run_powershell("Get-MpComputerStatus | Select-Object * | ConvertTo-Json -Depth 2")

def get_firewall_status():
    return run_powershell("Get-NetFirewallProfile | Select-Object Name,Enabled,DefaultInboundAction,DefaultOutboundAction | ConvertTo-Json")

def get_sensitive_services():
    sensitive_services = [
        "RemoteRegistry", "WinRM", "TermService", 
        "SSHD", "FTPSVC", "SQLSERVERAGENT"
    ]
    return run_powershell(
        f"Get-Service | Where-Object {{ $_.Name -in {sensitive_services} }} | "
        "Select-Object Name,DisplayName,Status,StartType | ConvertTo-Json"
    )

def get_update_status():
    return run_powershell("(New-Object -ComObject Microsoft.Update.Session).CreateUpdateSearcher().Search('IsInstalled=0').Updates | Select-Object Title,Description | ConvertTo-Json")

def get_network_security():
    return run_powershell("Get-NetConnectionProfile | Select-Object Name,InterfaceAlias,NetworkCategory,IPv4Connectivity | ConvertTo-Json")

def get_disk_security():
    return run_powershell("Get-Volume | Select-Object DriveLetter,FileSystemLabel,FileSystem,SizeRemaining,Size | ConvertTo-Json")

def get_user_accounts():
    return run_powershell("Get-LocalUser | Select-Object Name,Enabled,LastLogon,PasswordRequired,PasswordChangeable | ConvertTo-Json")

def get_audit_policies():
    return run_powershell("auditpol /get /category:* | Out-String")

def get_installed_software():
    return run_powershell("Get-ItemProperty HKLM:\\Software\\Wow6432Node\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\* | "
                         "Select-Object DisplayName,DisplayVersion,Publisher,InstallDate | ConvertTo-Json")

def get_suspicious_processes():
    return run_powershell("Get-Process | Where-Object { $_.CPU -gt 50 -or $_.WorkingSet -gt 500MB } | "
                         "Select-Object Name,CPU,WorkingSet,Path | ConvertTo-Json")

def get_open_ports():
    return run_powershell("Get-NetTCPConnection -State Listen | Select-Object LocalAddress,LocalPort,OwningProcess | "
                         "Group-Object LocalPort | Select-Object Count,Name,@{Name='Process';Expression={($_.Group | Select-Object -First 1).OwningProcess}} | ConvertTo-Json")

def get_gpo_applied():
    return run_powershell("gpresult /R | Out-String")

def get_windows_security_settings():
    return run_powershell("Get-ItemProperty HKLM:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Policies\\System | "
                         "Select-Object * | ConvertTo-Json")

# Gestion des logs et rapports
def generate_report(data):
    report = "=== RAPPORT DE SÉCURITÉ COMPLET ===\n\n"
    for category, content in data.items():
        report += f"[{category.upper()}]\n{content}\n\n"
    
    now = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filename = f"security_audit_report_{now}.json"
    
    with open(filename, "w") as f:
        json.dump(data, f, indent=2)
    
    return report, filename

def save_custom_report(data):
    file = filedialog.asksaveasfilename(
        defaultextension=".json",
        filetypes=[("JSON", "*.json"), ("Texte", "*.txt"), ("Tous", "*.*")]
    )
    if file:
        with open(file, "w") as f:
            json.dump(data, f, indent=2)
        messagebox.showinfo("Succès", f"Rapport sauvegardé:\n{file}")

# Thread d'analyse
def threaded_analysis():
    try:
        progress["maximum"] = 14
        progress["value"] = 0
        result_text.delete("1.0", tk.END)
        chat_history.insert(tk.END, "Début de l'analyse de sécurité...\n", "system")
        
        # Exécution des analyses
        results = {}
        for i, (name, func) in enumerate(get_system_security_status().items()):
            chat_history.insert(tk.END, f"Analyse en cours: {name}...\n", "system")
            results[name] = func()
            progress["value"] = i + 1
            root.update_idletasks()
        
        # Génération du rapport
        report, filename = generate_report(results)
        result_text.insert(tk.END, report)
        
        chat_history.insert(tk.END, f"Analyse terminée. Rapport sauvegardé: {filename}\n", "success")
        messagebox.showinfo("Terminé", "L'analyse de sécurité est terminée.\nLe rapport a été sauvegardé.")
        
    except Exception as e:
        chat_history.insert(tk.END, f"Erreur: {str(e)}\n", "error")
        messagebox.showerror("Erreur", f"Une erreur est survenue:\n{str(e)}")

# Fonctions pour la chatbox
def send_message():
    message = chat_entry.get()
    if message.strip():
        chat_history.insert(tk.END, f"Vous: {message}\n", "user")
        chat_entry.delete(0, tk.END)
        
        # Réponses automatiques simples
        if "aide" in message.lower():
            chat_history.insert(tk.END, "Assistant: Tapez 'analyse' pour lancer un scan, 'rapport' pour générer un rapport, ou 'quitter' pour fermer.\n", "bot")
        elif "analyse" in message.lower():
            chat_history.insert(tk.END, "Assistant: Lancement de l'analyse de sécurité...\n", "bot")
            run_analysis()
        elif "rapport" in message.lower():
            chat_history.insert(tk.END, "Assistant: Génération du rapport en cours...\n", "bot")
        elif "merci" in message.lower():
            chat_history.insert(tk.END, "Assistant: De rien! Comment puis-je vous aider?\n", "bot")
        else:
            chat_history.insert(tk.END, "Assistant: Je n'ai pas compris. Tapez 'aide' pour les options.\n", "bot")
        
        chat_history.see(tk.END)

def run_analysis():
    if not check_admin():
        return
    threading.Thread(target=threaded_analysis, daemon=True).start()

# Interface améliorée
root = tk.Tk()
root.title("🛡️ Enterprise Security Auditor Pro - v2.0")
root.geometry("1200x800")
root.configure(bg="#f0f0f0")

# Style
style = ttk.Style()
style.theme_use("clam")
style.configure("TFrame", background="#f0f0f0")
style.configure("TLabel", background="#f0f0f0", font=("Segoe UI", 10))
style.configure("TButton", font=("Segoe UI", 10), padding=6)
style.configure("TNotebook", background="#f0f0f0")
style.configure("TNotebook.Tab", font=("Segoe UI", 10, "bold"))
style.map("TButton", background=[("active", "#e0e0e0")])

# Notebook (onglets)
notebook = ttk.Notebook(root)
notebook.pack(fill="both", expand=True, padx=10, pady=10)

# Onglet Analyse
analysis_frame = ttk.Frame(notebook)
notebook.add(analysis_frame, text="🔍 Analyse de Sécurité")

header = ttk.Label(analysis_frame, 
                  text="Enterprise Security Auditor Pro", 
                  font=("Segoe UI", 16, "bold"))
header.pack(pady=10)

controls_frame = ttk.Frame(analysis_frame)
controls_frame.pack(fill="x", padx=10, pady=5)

ttk.Button(controls_frame, text="▶ Lancer l'Analyse Complète", 
          command=run_analysis).pack(side="left", padx=5)
ttk.Button(controls_frame, text="📊 Exporter le Rapport", 
          command=lambda: save_custom_report(get_system_security_status())).pack(side="left", padx=5)
ttk.Button(controls_frame, text="🆘 Aide", 
          command=lambda: messagebox.showinfo("Aide", 
          "Cet outil effectue une analyse complète de la sécurité du système.\n"
          "1. Cliquez sur 'Lancer l'Analyse' pour commencer\n"
          "2. Consultez les résultats dans l'onglet Rapport\n"
          "3. Exportez le rapport si nécessaire")).pack(side="right", padx=5)

progress = ttk.Progressbar(analysis_frame, orient="horizontal", 
                          length=600, mode="determinate")
progress.pack(fill="x", padx=10, pady=5)

result_text = scrolledtext.ScrolledText(analysis_frame, 
                                      height=20, 
                                      width=120, 
                                      font=("Consolas", 9), 
                                      wrap=tk.WORD)
result_text.pack(fill="both", expand=True, padx=10, pady=10)

# Onglet Chatbox
chat_frame = ttk.Frame(notebook)
notebook.add(chat_frame, text="💬 Assistant")

chat_history = scrolledtext.ScrolledText(chat_frame, 
                                       height=20, 
                                       width=120, 
                                       font=("Segoe UI", 10), 
                                       wrap=tk.WORD)
chat_history.pack(fill="both", expand=True, padx=10, pady=10)

# Configuration des tags pour le chat
chat_history.tag_config("user", foreground="blue")
chat_history.tag_config("bot", foreground="green")
chat_history.tag_config("system", foreground="gray")
chat_history.tag_config("error", foreground="red")
chat_history.tag_config("success", foreground="dark green")

chat_history.insert(tk.END, "Assistant de Sécurité: Bonjour! Tapez 'aide' pour les options.\n", "bot")

input_frame = ttk.Frame(chat_frame)
input_frame.pack(fill="x", padx=10, pady=5)

chat_entry = ttk.Entry(input_frame, font=("Segoe UI", 10))
chat_entry.pack(side="left", fill="x", expand=True, padx=5)
chat_entry.bind("<Return>", lambda e: send_message())

ttk.Button(input_frame, text="Envoyer", command=send_message).pack(side="right", padx=5)

# Onglet Outils
tools_frame = ttk.Frame(notebook)
notebook.add(tools_frame, text="🛠️ Outils")

tools = [
    ("Vérifier les ports ouverts", lambda: result_text.insert(tk.END, get_open_ports())),
    ("Analyser les processus", lambda: result_text.insert(tk.END, get_suspicious_processes())),
    ("Vérifier les mises à jour", lambda: result_text.insert(tk.END, get_update_status())),
    ("Audit des politiques", lambda: result_text.insert(tk.END, get_audit_policies())),
    ("GPO Appliquées", lambda: result_text.insert(tk.END, get_gpo_applied()))
]

for i, (name, cmd) in enumerate(tools):
    btn = ttk.Button(tools_frame, text=name, command=cmd)
    btn.grid(row=i//3, column=i%3, padx=5, pady=5, sticky="ew")

# Status bar
status_bar = ttk.Label(root, text="Prêt", relief="sunken", anchor="w")
status_bar.pack(fill="x", side="bottom", ipady=2)

# Vérification admin au démarrage
if not check_admin():
    root.withdraw()
    root.after(100, root.destroy)
    exit()

root.mainloop()
os.system("pause")