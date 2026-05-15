
from kivy.lang import Builder
from kivymd.app import MDApp
from kivymd.uix.screen import Screen
from kivymd.uix.button import MDRaisedButton
from kivymd.uix.textfield import MDTextField
from kivymd.uix.label import MDLabel
from kivymd.uix.list import MDList, OneLineListItem
from kivymd.uix.snackbar import Snackbar
import requests
import hashlib
import sqlite3

KV = '''
Screen:
    MDLabel:
        text: "Vérifier si votre email ou mot de passe a fuité"
        halign: "center"
        pos_hint: {"center_y": 0.85}
    
    MDTextField:
        id: input_data
        hint_text: "Entrez votre email ou mot de passe"
        pos_hint: {"center_x": 0.5, "center_y": 0.7}
        size_hint_x: 0.8

    MDRaisedButton:
        text: "Vérifier"
        pos_hint: {"center_x": 0.5, "center_y": 0.6}
        on_press: app.check_breach()

    MDLabel:
        id: result_label
        text: ""
        halign: "center"
        pos_hint: {"center_y": 0.5}

    MDLabel:
        text: "Historique des vérifications"
        halign: "center"
        pos_hint: {"center_y": 0.35}

    ScrollView:
        size_hint_y: 0.3
        pos_hint: {"center_x": 0.5, "center_y": 0.2}
        MDList:
            id: history_list
'''

class DataLeakCheckerApp(MDApp):
    def build(self):
        self.create_db()
        return Builder.load_string(KV)

    def create_db(self):
        conn = sqlite3.connect("history.db")
        cursor = conn.cursor()
        cursor.execute("CREATE TABLE IF NOT EXISTS history (id INTEGER PRIMARY KEY, data TEXT, status TEXT)")
        conn.commit()
        conn.close()

    def check_breach(self):
        user_input = self.root.ids.input_data.text
        result_label = self.root.ids.result_label

        if "@" in user_input:
            # Vérification de l'email
            url = f"https://haveibeenpwned.com/api/v3/breachedaccount/{user_input}"
            headers = {"hibp-api-key": "VOTRE_CLE_API"}
            response = requests.get(url, headers=headers)

            if response.status_code == 200:
                result = "Alerte : Email compromis !"
                Snackbar(text="Votre email a fuité sur Internet !").open()
            else:
                result = "Email sécurisé !"
                Snackbar(text="Votre email est sécurisé.").open()

        else:
            # Vérification du mot de passe
            sha1_password = hashlib.sha1(user_input.encode()).hexdigest().upper()
            first5, rest = sha1_password[:5], sha1_password[5:]
            url = f"https://api.pwnedpasswords.com/range/{first5}"
            response = requests.get(url)

            if rest in response.text:
                result = "Alerte : Mot de passe compromis !"
                Snackbar(text="Ce mot de passe a déjà fuité !").open()
            else:
                result = "Mot de passe sécurisé !"
                Snackbar(text="Ce mot de passe est sûr.").open()

        result_label.text = result
        self.save_history(user_input, result)
        self.load_history()

    def save_history(self, data, status):
        conn = sqlite3.connect("history.db")
        cursor = conn.cursor()
        cursor.execute("INSERT INTO history (data, status) VALUES (?, ?)", (data, status))
        conn.commit()
        conn.close()

    def load_history(self):
        conn = sqlite3.connect("history.db")
        cursor = conn.cursor()
        cursor.execute("SELECT data, status FROM history ORDER BY id DESC LIMIT 5")
        history = cursor.fetchall()
        conn.close()

        history_list = self.root.ids.history_list
        history_list.clear_widgets()
        for entry in history:
            history_list.add_widget(OneLineListItem(text=f"{entry[0]} - {entry[1]}"))

if __name__ == "__main__":
    DataLeakCheckerApp().run()