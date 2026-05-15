import os
import subprocess
import ipaddress
import paramiko
import tkinter as tk
from tkinter import messagebox, ttk, simpledialog
import psutil
import socket

class NetworkSecurityApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sécurité Réseau")
        self.root.geometry("800x500")
        
        self.devices = []
        self.selected_services_table = None
        
        self.style = ttk.Style()
        self.style.configure("TButton", font=("Arial", 12), bg="yellow")
        self.style.configure("Treeview.Heading", font=("Arial", 12, "bold"))
        
        self.menu_bar = tk.Menu(self.root)
        self.root.config(menu=self.menu_bar)
        
        self.file_menu = tk.Menu(self.menu_bar, tearoff=0)
        self.file_menu.add_command(label="Quitter", command=self.root.quit)
        self.menu_bar.add_cascade(label="Fichier", menu=self.file_menu)
        
        self.help_menu = tk.Menu(self.menu_bar, tearoff=0)
        self.help_menu.add_command(label="À propos", command=self.show_about)
        self.menu_bar.add_cascade(label="Aide", menu=self.help_menu)
        
        self.main_frame = tk.Frame(self.root)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        button_frame = tk.Frame(self.main_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(button_frame, text="Scanner Réseau", command=self.scan_network).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Ajouter un Appareil", command=self.add_device).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Supprimer un Appareil", command=self.remove_device).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Bloquer un Service", command=self.block_service).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Lister Services et Applications", command=self.list_services).pack(side=tk.LEFT, padx=5)
        
        self.devices_table = ttk.Treeview(self.main_frame, columns=("Nom", "IP"), show='headings', height=15)
        self.devices_table.heading("Nom", text="Nom")
        self.devices_table.heading("IP", text="IP")
        self.devices_table.column("Nom", width=200)
        self.devices_table.column("IP", width=200)
        self.devices_table.pack(fill=tk.BOTH, expand=True)

    def scan_network(self):
        self.devices = []
        network = simpledialog.askstring("Scanner Réseau", "Entrez l'adresse du réseau (ex: 192.168.1.0/24):")
        if network:
            try:
                net = ipaddress.ip_network(network, strict=False)
                for ip in net.hosts():
                    ip_str = str(ip)
                    if self.ping_device(ip_str):
                        self.devices.append(("Appareil", ip_str))
                self.update_table()
            except ValueError:
                messagebox.showwarning("Erreur", "Adresse réseau invalide.")
    
    def ping_device(self, ip):
        response = os.system(f"ping -n 1 -w 1 {ip}")  # Pour Windows
        return response == 0

    def add_device(self):
        name = simpledialog.askstring("Ajouter Appareil", "Entrez le nom de l'appareil :")
        ip = simpledialog.askstring("Ajouter Appareil", "Entrez l'adresse IP de l'appareil :")
        if name and ip:
            self.devices.append((name, ip))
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

    def list_services(self):
        services_window = tk.Toplevel(self.root)
        services_window.title("Services et Applications")
        services_window.geometry("800x400")
        
        services_table = ttk.Treeview(services_window, columns=("Nom", "PID", "Mémoire", "Nom Hôte"), show='headings', height=20)
        services_table.heading("Nom", text="Nom")
        services_table.heading("PID", text="PID")
        services_table.heading("Mémoire", text="Mémoire (Ko)")
        services_table.heading("Nom Hôte", text="Nom Hôte")
        
        services_table.column("Nom", width=300)
        services_table.column("PID", width=100)
        services_table.column("Mémoire", width=120)
        services_table.column("Nom Hôte", width=200)
        services_table.pack(fill=tk.BOTH, expand=True)

        self.selected_services_table = services_table

        ip = simpledialog.askstring("Services", "Entrez l'adresse IP de l'appareil ou son nom (laissez vide pour local):")

        try:
            if ip:
                hostname, services = self.get_remote_services(ip)
            else:
                hostname = self.get_local_hostname()
                services = [(proc.info['name'], proc.info['pid'], proc.info['memory_info'].rss // 1024) 
                            for proc in psutil.process_iter(['pid', 'name', 'memory_info'])]

            for name, pid, mem in services:
                services_table.insert("", "end", values=(name, pid, mem, hostname))

        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible de récupérer les services : {e}")

    def block_service(self):
        selected_item = self.selected_services_table.selection()
        if not selected_item:
            messagebox.showwarning("Aucun processus", "Veuillez sélectionner un processus à arrêter.")
            return

        for item in selected_item:
            name, pid, _, hostname = self.selected_services_table.item(item, "values")
            confirm = messagebox.askyesno("Confirmer", f"Voulez-vous arrêter le processus {name} (PID {pid}) sur {hostname} ?")
            if not confirm:
                return

            if hostname == self.get_local_hostname():
                try:
                    proc = psutil.Process(int(pid))
                    proc.terminate()
                    messagebox.showinfo("Succès", f"Processus {name} arrêté.")
                except Exception as e:
                    messagebox.showerror("Erreur", f"Échec de l'arrêt du processus : {e}")
            else:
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
        username = simpledialog.askstring("SSH", "Nom d'utilisateur SSH :", initialvalue="root")
        password = simpledialog.askstring("SSH", f"Mot de passe pour {username}@{ip} :", show="*")
        services = []

        try:
            ssh = paramiko.SSHClient()
            ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            ssh.connect(ip, username=username, password=password)
            
            stdin, stdout, stderr = ssh.exec_command("ps -eo pid,comm,rss --sort=-rss")
            lines = stdout.readlines()[1:]

            for line in lines:
                parts = line.split()
                if len(parts) >= 3:
                    pid = int(parts[0])
                    name = parts[1]
                    mem = int(parts[2])
                    services.append((name, pid, mem))

            hostname = self.get_hostname_from_ssh(ip, username, password)
            ssh.close()
            return hostname, services

        except Exception as e:
            raise Exception(f"Erreur SSH : {e}")

    def get_local_hostname(self):
        try:
            return socket.gethostname()
        except Exception as e:
            return f"Erreur : {e}"

    def get_hostname_from_ssh(self, ip, username="root", password=None):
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
        for row in self.devices_table.get_children():
            self.devices_table.delete(row)
        for device in self.devices:
            self.devices_table.insert("", "end", values=device)

    def show_about(self):
        messagebox.showinfo("À propos", "Application de Sécurité Réseau\nVersion 1.0")

if __name__ == "__main__":
    root = tk.Tk()
    root.title("computerscansecurity")
    root.configure(bg="gray")
    app = NetworkSecurityApp(root)
    root.mainloop()
