import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import subprocess
import platform
import os
import ctypes
import datetime
import threading

# Vérifie si l'utilisateur est administrateur
def check_admin():
    if not ctypes.windll.shell32.IsUserAnAdmin():
        messagebox.showwarning("Permissions", "Lancez cette application en tant qu'administrateur.")
        return False
    return True

# Exécute une commande PowerShell
def run_cmd(cmd):
    try:
        result = subprocess.check_output(cmd, shell=True, text=True)
        return result.strip()
    except subprocess.CalledProcessError as e:
        return f"Erreur : {e}"

# Fonctions d’analyse (chaque étape mise à jour dans la barre)
def get_antivirus_info():
    return run_cmd("powershell Get-CimInstance -Namespace root/securitycenter2 -ClassName AntiVirusProduct")

def get_firewall_info():
    return run_cmd("powershell Get-NetFirewallProfile")

def get_system_info():
    return f"""Système d'exploitation : {platform.system()} {platform.release()}
Architecture : {platform.architecture()[0]}
Nom de la machine : {platform.node()}
Processeur : {platform.processor()}
"""

def get_running_services():
    return run_cmd("powershell Get-Service | Where-Object {$_.Status -eq 'Running'} | Select-Object -First 10")

def get_windows_update_info():
    return run_cmd("powershell (New-Object -ComObject Microsoft.Update.AutoUpdate).Results")

# Sauvegarder dans un fichier log
def log_results(data):
    now = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    with open(f"log_securite_{now}.txt", "w", encoding="utf-8") as f:
        f.write(data)

# Enregistrer manuellement
def save_report(data):
    file = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Fichier texte", "*.txt")])
    if file:
        with open(file, "w", encoding="utf-8") as f:
            f.write(data)
        messagebox.showinfo("Succès", "Rapport sauvegardé.")

# Thread d'analyse
def threaded_analysis():
    progress["maximum"] = 5
    progress["value"] = 0

    result_text.delete("1.0", tk.END)

    system = get_system_info()
    progress["value"] += 1
    root.update_idletasks()

    antivirus = get_antivirus_info()
    progress["value"] += 1
    root.update_idletasks()

    firewall = get_firewall_info()
    progress["value"] += 1
    root.update_idletasks()

    services = get_running_services()
    progress["value"] += 1
    root.update_idletasks()

    updates = get_windows_update_info()
    progress["value"] += 1
    root.update_idletasks()

    final_report = (
        "=== RAPPORT DE SECURITE ===\n\n"
        f"[SYSTEME]\n{system}\n\n"
        f"[ANTIVIRUS]\n{antivirus}\n\n"
        f"[PARE-FEU]\n{firewall}\n\n"
        f"[SERVICES ACTIFS]\n{services}\n\n"
        f"[MISES À JOUR]\n{updates}\n"
    )

    result_text.insert(tk.END, final_report)
    log_results(final_report)
    messagebox.showinfo("Analyse terminée", "L'analyse est terminée.")

# Lance l’analyse en thread
def run_analysis():
    threading.Thread(target=threaded_analysis).start()

# === INTERFACE ===
root = tk.Tk()
root.title("🔐 Security Auditor Pro - Edition Entreprise")
root.geometry("1000x700")
root.configure(bg="white")

style = ttk.Style(root)
style.theme_use("clam")
style.configure("TButton", font=("Segoe UI", 10), padding=6)
style.configure("TLabel", font=("Segoe UI", 11), background="white")

main_frame = ttk.Frame(root, padding=20)
main_frame.pack(fill="both", expand=True)

ttk.Label(main_frame, text="🔒 Outil d'Audit de Sécurité Professionnel", font=("Segoe UI", 20, "bold")).pack(pady=10)

ttk.Button(main_frame, text="▶ Lancer l’analyse", command=run_analysis).pack(pady=10)

progress = ttk.Progressbar(main_frame, orient="horizontal", length=600, mode="determinate")
progress.pack(pady=5)

result_text = scrolledtext.ScrolledText(main_frame, height=25, width=120, font=("Courier New", 10), wrap=tk.WORD)
result_text.pack(pady=10)

btn_frame = ttk.Frame(main_frame)
btn_frame.pack(pady=10)

ttk.Button(btn_frame, text="💾 Sauvegarder le rapport", command=lambda: save_report(result_text.get("1.0", tk.END))).grid(row=0, column=0, padx=10)
ttk.Button(btn_frame, text="❌ Quitter", command=root.quit).grid(row=0, column=1, padx=10)

# Vérifie admin au démarrage
check_admin()

root.mainloop()
