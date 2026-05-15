import tkinter as tk
from tkinter import messagebox
import cv2
import os

class FaceRecognitionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Reconnaissance Faciale")
        self.root.geometry("400x300")

        tk.Label(self.root, text="Application de Reconnaissance Faciale", font=("Arial", 16)).pack(pady=20)
        tk.Button(self.root, text="Scanner un visage", command=self.start_recognition).pack(pady=10)
        tk.Button(self.root, text="Quitter", command=self.root.quit).pack(pady=10)

    def start_recognition(self):
        # Charger un classificateur pré-entraîné pour détecter les visages
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

        # Ouvrir la caméra
        cap = cv2.VideoCapture(0)

        if not cap.isOpened():
            messagebox.showerror("Erreur", "Impossible d'accéder à la caméra")
            return

        messagebox.showinfo("Info", "Appuyez sur 'Q' pour quitter la reconnaissance")

        while True:
            # Capturer une image de la caméra
            ret, frame = cap.read()
            if not ret:
                break

            # Convertir en niveaux de gris
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

            # Détecter les visages
            faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))

            # Dessiner des rectangles autour des visages détectés
            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)

            # Afficher le flux vidéo
            cv2.imshow("Reconnaissance Faciale", frame)

            # Quitter si 'Q' est pressé
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        # Libérer les ressources
        cap.release()
        cv2.destroyAllWindows()

# Lancer l'application
if __name__ == "__main__":
    root = tk.Tk()
    app = FaceRecognitionApp(root)
    root.mainloop()
