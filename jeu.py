class Joueur:
    def __init__(self, nom):
        self.nom = nom
        self.niveau = 1
        self.hp = 100
        self.mp = 50
        self.stats = {"Force": 10, "Agilité": 8, "Endurance": 9, "Intelligence": 7, "Chance": 5}
        self.xp = 0

    def afficher_stats(self):
        print(f"Nom : {self.nom}, Niveau : {self.niveau}")
        print(f"HP : {self.hp}, MP : {self.mp}")
        print("Statistiques :")
        for stat, valeur in self.stats.items():
            print(f"- {stat} : {valeur}")

    def gagner_xp(self, points):
        self.xp += points
        if self.xp >= 100:  # Par exemple, monter de niveau après 100 XP
            self.niveau += 1
            self.xp -= 100
            print(f"{self.nom} est monté au niveau {self.niveau} !")

# Exemple d'utilisation
joueur = Joueur("Shadow Reaper")
joueur.afficher_stats()
joueur.gagner_xp(120)
