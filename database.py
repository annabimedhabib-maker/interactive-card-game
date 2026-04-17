"""
database.py - Gestionnaire de base de données pour Penguin Party
Gère les connexions utilisateurs et les statistiques
"""

import sqlite3
import os


class GestionnaireBD:
    """Gestionnaire de base de données pour les comptes utilisateurs"""

    def __init__(self):
        self.fichier_bd = "penguin_party.db"
        self.connexion = None
        self.initialiser_bd()

    def initialiser_bd(self) -> None:
        """Se connecter à la base de données SQLite"""
        try:
            # Créer le dossier data s'il n'existe pas
            if not os.path.exists("data"):
                os.makedirs("data")

            # Connexion à la base de données
            self.connexion = sqlite3.connect(os.path.join("data", self.fichier_bd))
            curseur = self.connexion.cursor()

            # Créer la table des joueurs si elle n'existe pas
            curseur.execute("""
                CREATE TABLE IF NOT EXISTS utilisateurs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    pseudo TEXT UNIQUE NOT NULL,
                    mdp TEXT NOT NULL,
                    nb_victoires INTEGER DEFAULT 0,
                    nb_defaites INTEGER DEFAULT 0,
                    total_parties INTEGER DEFAULT 0
                )
            """)

            # Vérifier si le compte test existe
            curseur.execute("SELECT COUNT(*) FROM utilisateurs WHERE pseudo = 'test'")
            if curseur.fetchone()[0] == 0:
                # Créer le compte test
                curseur.execute(
                    "INSERT INTO utilisateurs (pseudo, mdp) VALUES (?, ?)",
                    ('test', 'test123')
                )

            self.connexion.commit()
            print("Connexion BD établie avec succès")

        except Exception as erreur:
            print(f"Erreur d'initialisation BD: {erreur}")
            if self.connexion:
                self.connexion.close()
            self.connexion = None

    def authentifier_joueur(self, pseudo: str, mdp: str) -> bool:
        """Vérifier les identifiants de connexion"""
        if not pseudo or not mdp:
            print("Identifiants incomplets")
            return False

        try:
            if not self.connexion:
                self.initialiser_bd()
                if not self.connexion:
                    print("Échec de connexion BD")
                    return pseudo == "test" and mdp == "test123"

            curseur = self.connexion.cursor()
            curseur.execute(
                "SELECT COUNT(*) FROM utilisateurs WHERE pseudo = ? AND mdp = ?",
                (pseudo, mdp)
            )
            resultat = curseur.fetchone()[0]

            if resultat > 0:
                print(f"Authentification réussie: {pseudo}")
                return True
            else:
                print(f"Échec authentification: {pseudo}")
                return False

        except Exception as erreur:
            print(f"Erreur authentification: {erreur}")
            return False

    def enregistrer_joueur(self, pseudo: str, mdp: str) -> bool:
        """Créer un nouveau compte"""
        if not pseudo or not mdp:
            print("Données inscription incomplètes")
            return False

        try:
            if not self.connexion:
                self.initialiser_bd()
                if not self.connexion:
                    print("Échec connexion BD")
                    return False

            curseur = self.connexion.cursor()

            # Vérifier si le pseudo existe
            curseur.execute("SELECT COUNT(*) FROM utilisateurs WHERE pseudo = ?", (pseudo,))
            if curseur.fetchone()[0] > 0:
                print(f"Pseudo {pseudo} déjà utilisé")
                return False

            # Créer le compte
            curseur.execute(
                "INSERT INTO utilisateurs (pseudo, mdp) VALUES (?, ?)",
                (pseudo, mdp)
            )
            self.connexion.commit()
            print(f"Inscription réussie: {pseudo}")
            return True

        except Exception as erreur:
            print(f"Erreur inscription: {erreur}")
            return False

    def obtenir_stats(self, pseudo: str) -> dict:
        """Récupérer les statistiques d'un joueur"""
        try:
            if not self.connexion:
                self.initialiser_bd()
                if not self.connexion:
                    return {"nb_victoires": 0, "nb_defaites": 0, "total_parties": 0}

            curseur = self.connexion.cursor()
            curseur.execute("""
                SELECT nb_victoires, nb_defaites, total_parties
                FROM utilisateurs
                WHERE pseudo = ?
            """, (pseudo,))

            donnees = curseur.fetchone()
            if donnees:
                return {
                    "nb_victoires": donnees[0],
                    "nb_defaites": donnees[1],
                    "total_parties": donnees[2]
                }
            return {"nb_victoires": 0, "nb_defaites": 0, "total_parties": 0}

        except Exception as erreur:
            print(f"Erreur récupération stats: {erreur}")
            return {"nb_victoires": 0, "nb_defaites": 0, "total_parties": 0}

    def maj_stats(self, pseudo: str, victoire: bool) -> None:
        """Mettre à jour les statistiques d'un joueur"""
        try:
            if not self.connexion:
                self.initialiser_bd()
                if not self.connexion or not pseudo:
                    return

            curseur = self.connexion.cursor()
            curseur.execute("""
                UPDATE utilisateurs
                SET total_parties = total_parties + 1,
                    nb_victoires = nb_victoires + ?,
                    nb_defaites = nb_defaites + ?
                WHERE pseudo = ?
            """, (1 if victoire else 0, 0 if victoire else 1, pseudo))
            self.connexion.commit()

        except Exception as erreur:
            print(f"Erreur mise à jour stats: {erreur}")

    def fermer_bd(self) -> None:
        """Fermer la connexion à la base de données"""
        if self.connexion:
            try:
                self.connexion.close()
                self.connexion = None
            except Exception as erreur:
                print(f"Erreur fermeture BD: {erreur}")

    def __del__(self):
        """Destructeur pour fermer automatiquement la connexion"""
        self.fermer_bd()