import pygame
import random
from database import GestionnaireBD
from pygame.locals import *

from objet import (Bouton, Carte, Pyramide, Joueur, charger_images, LARGEUR_ECRAN, HAUTEUR_ECRAN, LARGEUR_CARTE,
                   HAUTEUR_CARTE,
                   BLANC, NOIR, GRIS, BLEU, ROUGE, VERT, JAUNE, BLEU_FONCE, GRIS_CLAIR)


class SaisieNomJoueur:
    def __init__(self):
        self.noms = ["", "", "", ""]
        self.index_actif = 0
        self.longueur_max = 20

    def gerer_saisie(self, event):
        if event.key == pygame.K_TAB:
            self.index_actif = (self.index_actif + 1) % len(self.noms)
        elif event.key == pygame.K_BACKSPACE:
            self.noms[self.index_actif] = self.noms[self.index_actif][:-1]
        elif event.unicode.isprintable() and len(event.unicode) == 1:
            if len(self.noms[self.index_actif]) < self.longueur_max:
                self.noms[self.index_actif] += event.unicode

    def obtenir_noms(self, nb_joueurs):
        return [nom if nom else f"Joueur {i + 1}" for i, nom in enumerate(self.noms[:nb_joueurs])]


class Jeu:
    def __init__(self):
        self.boutons_menu = None
        self.HAUTEUR_ECRAN = HAUTEUR_ECRAN
        self.LARGEUR_ECRAN = LARGEUR_ECRAN
        self.etat = "MENU"
        self.joueurs = []
        self.index_joueur_actuel = 0
        self.pyramide = Pyramide()
        self.images = charger_images()
        self.bd = GestionnaireBD()
        self.utilisateur_actuel = None
        self.nb_joueurs = 2
        self.mode_jeu = "LOCAL"
        self.message = ""
        self.timer_message = 0o3
        self.horloge = pygame.time.Clock()
        self.FPS = 60
        self.saisie_inscription = {"pseudo": "", "mdp": "", "confirmer_mdp": "", "actif": "pseudo"}
        self.saisie_nom_joueur = SaisieNomJoueur()
        self.boutons_menu_connecte = None
        self.stats_joueur = None

        # Charger l'image de fond
        try:
            self.fond_image = pygame.image.load("fond.png")
            self.fond_image = pygame.transform.scale(self.fond_image, (LARGEUR_ECRAN, HAUTEUR_ECRAN))
        except pygame.error as e:
            print(f"Erreur lors du chargement de l'image de fond: {e}")
            self.fond_image = None

        self.init_elements_jeu()

    def init_elements_jeu(self) -> None:
        # Boutons du menu principal avec nouvelle position pour le titre
        self.boutons_menu = [
            Bouton(LARGEUR_ECRAN // 2 - 100, HAUTEUR_ECRAN // 2 - 50, 200, 50, "Connexion", GRIS, BLANC),
            Bouton(LARGEUR_ECRAN // 2 - 100, HAUTEUR_ECRAN // 2 + 20, 200, 50, "S'inscrire", GRIS, BLANC),
            Bouton(LARGEUR_ECRAN // 2 - 100, HAUTEUR_ECRAN // 2 + 90, 200, 50, "Partie Locale", GRIS, BLANC),
            Bouton(LARGEUR_ECRAN // 2 - 100, HAUTEUR_ECRAN // 2 + 160, 200, 50, "Règles du jeu", GRIS, BLANC),
            Bouton(LARGEUR_ECRAN // 2 - 100, HAUTEUR_ECRAN // 2 + 230, 200, 50, "Quitter", GRIS, BLANC)
        ]

        # Boutons du menu connecté
        self.boutons_menu_connecte = [
            Bouton(LARGEUR_ECRAN // 2 - 150, HAUTEUR_ECRAN // 2 - 50, 300, 50, "Jouer contre l'ordinateur", GRIS,
                   BLANC),
            Bouton(LARGEUR_ECRAN // 2 - 150, HAUTEUR_ECRAN // 2 + 20, 300, 50, "Voir mes statistiques", GRIS, BLANC),
            Bouton(LARGEUR_ECRAN // 2 - 150, HAUTEUR_ECRAN // 2 + 90, 300, 50, "Déconnexion", ROUGE, (255, 200, 200))
        ]

        # Boutons pour le choix du nombre de joueurs
        self.boutons_nb_joueurs = [
            Bouton(LARGEUR_ECRAN // 2 - 150, HAUTEUR_ECRAN // 2 - 50, 80, 50, "2", GRIS, BLANC),
            Bouton(LARGEUR_ECRAN // 2 - 50, HAUTEUR_ECRAN // 2 - 50, 80, 50, "3", GRIS, BLANC),
            Bouton(LARGEUR_ECRAN // 2 + 50, HAUTEUR_ECRAN // 2 - 50, 80, 50, "4", GRIS, BLANC),
            Bouton(LARGEUR_ECRAN // 2 - 100, HAUTEUR_ECRAN // 2 + 50, 200, 50, "Commencer", VERT, BLANC)
        ]

        # Boutons de jeu
        self.boutons_jeu = [
            Bouton(LARGEUR_ECRAN - 150, HAUTEUR_ECRAN - 100, 130, 40, "Abandonner", ROUGE, (255, 100, 100)),
            Bouton(LARGEUR_ECRAN - 150, HAUTEUR_ECRAN - 50, 130, 40, "Passer", JAUNE, (255, 255, 150))
        ]

        # Champs de saisie
        self.saisie_connexion = {"pseudo": "", "mdp": "", "actif": "pseudo"}

    def show_message(self, msg: str, duration: int = 3000) -> None:
        self.message = msg
        self.timer_message = pygame.time.get_ticks() + duration

    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == QUIT:
            return False

        mouse_pos = pygame.mouse.get_pos()

        if self.etat == "MENU":
            return self._handle_menu_events(event, mouse_pos)
        elif self.etat == "CONNECTED_MENU":
            return self._handle_connected_menu_events(event, mouse_pos)
        elif self.etat == "PLAYER_COUNT":
            return self._handle_player_count_events(event, mouse_pos)
        elif self.etat == "LOGIN":
            return self._handle_login_events(event, mouse_pos)
        elif self.etat == "REGISTER":
            return self._handle_register_events(event, mouse_pos)
        elif self.etat == "GAME":
            return self._handle_game_events(event, mouse_pos)
        elif self.etat == "RULES":
            return self._handle_rules_events(event, mouse_pos)
        elif self.etat == "GAME_OVER":
            return self._handle_game_over_events(event, mouse_pos)
        elif self.etat == "STATS":
            return self._handle_stats_events(event, mouse_pos)

        return True

    def _handle_menu_events(self, event: pygame.event.Event, mouse_pos: tuple) -> bool:
        if event.type == MOUSEMOTION:
            for btn in self.boutons_menu:
                btn.verifier_survol(mouse_pos)

        elif event.type == MOUSEBUTTONDOWN and event.button == 1:
            for i, btn in enumerate(self.boutons_menu):
                if btn.est_clique(mouse_pos, True):
                    if i == 0:  # Connexion
                        self.etat = "LOGIN"
                    elif i == 1:  # S'inscrire
                        self.etat = "REGISTER"
                        self.saisie_inscription = {"pseudo": "", "mdp": "", "confirmer_mdp": "",
                                                   "actif": "pseudo"}
                    elif i == 2:  # Partie Locale
                        self.mode_jeu = "LOCAL"
                        self.etat = "PLAYER_COUNT"
                    elif i == 3:  # Règles
                        self.etat = "RULES"
                    elif i == 4:  # Quitter
                        return False
        return True

    def _handle_connected_menu_events(self, event: pygame.event.Event, mouse_pos: tuple) -> bool:
        if event.type == MOUSEMOTION:
            for btn in self.boutons_menu_connecte:
                btn.verifier_survol(mouse_pos)

        elif event.type == MOUSEBUTTONDOWN and event.button == 1:
            for i, btn in enumerate(self.boutons_menu_connecte):
                if btn.est_clique(mouse_pos, True):
                    if i == 0:  # Jouer contre l'ordinateur
                        self.mode_jeu = "VS_AI"
                        self.etat = "PLAYER_COUNT"
                    elif i == 1:  # Voir mes statistiques
                        self.stats_joueur = self.bd.obtenir_stats(self.utilisateur_actuel)
                        self.etat = "STATS"
                    elif i == 2:  # Déconnexion
                        self.utilisateur_actuel = None
                        self.etat = "MENU"
                        self.show_message("Déconnexion réussie")
        return True

    def _handle_player_count_events(self, event: pygame.event.Event, mouse_pos: tuple) -> bool:
        if event.type == MOUSEMOTION:
            for btn in self.boutons_nb_joueurs:
                btn.verifier_survol(mouse_pos)

        elif event.type == MOUSEBUTTONDOWN and event.button == 1:
            for i, btn in enumerate(self.boutons_nb_joueurs):
                if btn.est_clique(mouse_pos, True):
                    if i < 3:  # Boutons 2, 3, 4
                        self.nb_joueurs = i + 2
                        self.show_message(f"{self.nb_joueurs} joueurs sélectionnés")
                    elif i == 3:  # Commencer
                        if self.mode_jeu == "LOCAL":
                            # Vérifier si au moins un nom a été saisi
                            noms = self.saisie_nom_joueur.obtenir_noms(self.nb_joueurs)
                            if any(nom.strip() for nom in noms):
                                self._setup_game()
                                self.etat = "GAME"
                                self.show_message("Partie commencée !")
                            else:
                                self.show_message("Veuillez saisir au moins un nom de joueur")
                        else:
                            self._setup_game()
                            self.etat = "GAME"
                            self.show_message("Partie commencée !")

        elif event.type == KEYDOWN:
            if event.key == K_ESCAPE:
                self.etat = "MENU"
            elif self.mode_jeu == "LOCAL":
                self.saisie_nom_joueur.gerer_saisie(event)

        return True

    def _handle_login_events(self, event: pygame.event.Event, mouse_pos: tuple) -> bool:
        if event.type == KEYDOWN:
            if event.key == K_ESCAPE:
                self.etat = "MENU"
            elif event.key == K_RETURN:
                if self.bd.authentifier_joueur(self.saisie_connexion["pseudo"], self.saisie_connexion["mdp"]):
                    self.utilisateur_actuel = self.saisie_connexion["pseudo"]
                    self.etat = "CONNECTED_MENU"
                    self.show_message(f"Connexion réussie ! Bienvenue {self.utilisateur_actuel}")
                else:
                    self.show_message("Identifiants incorrects (essayez test/test123)")
            elif event.key == K_TAB:
                self.saisie_connexion["actif"] = "mdp" if self.saisie_connexion["actif"] == "pseudo" else "pseudo"
            elif event.key == K_BACKSPACE:
                if self.saisie_connexion["actif"] == "pseudo":
                    self.saisie_connexion["pseudo"] = self.saisie_connexion["pseudo"][:-1]
                else:
                    self.saisie_connexion["mdp"] = self.saisie_connexion["mdp"][:-1]
            else:
                if event.unicode.isprintable() and len(event.unicode) == 1:
                    if self.saisie_connexion["actif"] == "pseudo":
                        if len(self.saisie_connexion["pseudo"]) < 20:
                            self.saisie_connexion["pseudo"] += event.unicode
                    else:
                        if len(self.saisie_connexion["mdp"]) < 20:
                            self.saisie_connexion["mdp"] += event.unicode
        return True

    def _handle_register_events(self, event: pygame.event.Event, mouse_pos: tuple) -> bool:
        if event.type == KEYDOWN:
            if event.key == K_ESCAPE:
                self.etat = "MENU"
            elif event.key == K_RETURN:
                if not self.saisie_inscription["pseudo"] or not self.saisie_inscription["mdp"] or not \
                        self.saisie_inscription["confirmer_mdp"]:
                    self.show_message("Veuillez remplir tous les champs")
                elif self.saisie_inscription["mdp"] != self.saisie_inscription["confirmer_mdp"]:
                    self.show_message("Les mots de passe ne correspondent pas")
                elif len(self.saisie_inscription["mdp"]) < 6:
                    self.show_message("Le mot de passe doit contenir au moins 6 caractères")
                else:
                    if self.bd.enregistrer_joueur(self.saisie_inscription["pseudo"], self.saisie_inscription["mdp"]):
                        self.show_message("Compte créé avec succès !")
                        self.etat = "LOGIN"
                        self.saisie_connexion = {"pseudo": self.saisie_inscription["pseudo"], "mdp": "",
                                                 "actif": "mdp"}
                    else:
                        self.show_message("Nom d'utilisateur déjà pris")
            elif event.key == K_TAB:
                if self.saisie_inscription["actif"] == "pseudo":
                    self.saisie_inscription["actif"] = "mdp"
                elif self.saisie_inscription["actif"] == "mdp":
                    self.saisie_inscription["actif"] = "confirmer_mdp"
                else:
                    self.saisie_inscription["actif"] = "pseudo"
            elif event.key == K_BACKSPACE:
                if self.saisie_inscription["actif"] == "pseudo":
                    self.saisie_inscription["pseudo"] = self.saisie_inscription["pseudo"][:-1]
                elif self.saisie_inscription["actif"] == "mdp":
                    self.saisie_inscription["mdp"] = self.saisie_inscription["mdp"][:-1]
                else:
                    self.saisie_inscription["confirmer_mdp"] = self.saisie_inscription["confirmer_mdp"][:-1]
            else:
                if event.unicode.isprintable() and len(event.unicode) == 1:
                    if self.saisie_inscription["actif"] == "pseudo" and len(self.saisie_inscription["pseudo"]) < 20:
                        self.saisie_inscription["pseudo"] += event.unicode
                    elif self.saisie_inscription["actif"] == "mdp" and len(self.saisie_inscription["mdp"]) < 20:
                        self.saisie_inscription["mdp"] += event.unicode
                    elif self.saisie_inscription["actif"] == "confirmer_mdp" and len(
                            self.saisie_inscription["confirmer_mdp"]) < 20:
                        self.saisie_inscription["confirmer_mdp"] += event.unicode
        return True

    def _handle_game_events(self, event: pygame.event.Event, mouse_pos: tuple) -> bool:
        if not self.joueurs:
            return True

        joueur_actuel = self.joueurs[self.index_joueur_actuel]

        # Vérifier si le joueur actuel peut jouer
        peut_jouer = False
        for carte in joueur_actuel.cartes:
            if self.pyramide.get_positions_valides(carte):
                peut_jouer = True
                break

        if not peut_jouer and joueur_actuel.a_des_cartes():
            self.show_message(f"{joueur_actuel.nom} ne peut plus jouer et passe son tour")
            self._next_player()
            return True

        if event.type == MOUSEMOTION:
            for btn in self.boutons_jeu:
                btn.verifier_survol(mouse_pos)

            # Gestion du drag des cartes
            if joueur_actuel.est_humain:
                for carte in joueur_actuel.cartes:
                    if carte.dragging:
                        carte.update_pos(mouse_pos)

        elif event.type == MOUSEBUTTONDOWN and event.button == 1:
            # Vérifier les boutons
            for i, btn in enumerate(self.boutons_jeu):
                if btn.est_clique(mouse_pos, True):
                    if i == 0:  # Abandonner
                        joueur_actuel.elimine = True
                        joueur_actuel.points_penalite += len(joueur_actuel.cartes)
                        joueur_actuel.cartes = []
                        self.show_message(f"{joueur_actuel.nom} abandonne !")
                        self._next_player()
                    elif i == 1:  # Passer
                        self.show_message(f"{joueur_actuel.nom} passe son tour")
                        self._next_player()
                    return True

            # Vérifier les cartes si c'est un joueur humain
            if joueur_actuel.est_humain:
                for carte in joueur_actuel.cartes:
                    if carte.est_clique(mouse_pos):
                        carte.dragging = True
                        break

        elif event.type == MOUSEBUTTONUP and event.button == 1:
            if joueur_actuel.est_humain:
                for carte in joueur_actuel.cartes:
                    if carte.dragging:
                        place = False
                        for i, pos in enumerate(self.pyramide.positions):
                            pos_rect = pygame.Rect(pos["x"], pos["y"], LARGEUR_CARTE, HAUTEUR_CARTE)
                            if pos_rect.collidepoint(mouse_pos) and self.pyramide.peut_placer_carte(carte, i):
                                if self.pyramide.placer_carte(carte, i):
                                    joueur_actuel.retirer_carte(carte)
                                    place = True
                                    self.show_message(f"{joueur_actuel.nom} place une carte {carte.couleur}")

                                    if not joueur_actuel.a_des_cartes():
                                        joueur_actuel.points_penalite -= 2
                                        self.show_message(f"{joueur_actuel.nom} termine ses cartes ! -2 points")

                                    self._next_player()
                                    for joueur in self.joueurs:
                                        joueur.arranger_cartes()
                                    break

                        if not place:
                            carte.reset_pos()
                        carte.dragging = False

        # Gestion IA
        if not joueur_actuel.est_humain and joueur_actuel.a_des_cartes():
            if pygame.time.get_ticks() % 120 == 0:
                resultat = joueur_actuel.jouer_contre_ia(self.pyramide)
                if resultat:
                    carte, index_pos = resultat
                    if self.pyramide.placer_carte(carte, index_pos):
                        joueur_actuel.retirer_carte(carte)
                        self.show_message(f"{joueur_actuel.nom} (IA) place une carte {carte.couleur}")
                        if not joueur_actuel.a_des_cartes():
                            joueur_actuel.points_penalite -= 2
                            self.show_message(f"{joueur_actuel.nom} termine ses cartes ! -2 points")
                else:
                    self.show_message(f"{joueur_actuel.nom} (IA) ne peut plus jouer")

                self._next_player()
                for joueur in self.joueurs:
                    joueur.arranger_cartes()

        return True

    def _handle_rules_events(self, event: pygame.event.Event, mouse_pos: tuple) -> bool:
        if event.type == KEYDOWN and event.key == K_ESCAPE:
            self.etat = "MENU"
        elif event.type == MOUSEBUTTONDOWN and event.button == 1:
            back_button_rect = pygame.Rect(LARGEUR_ECRAN // 2 - 75, HAUTEUR_ECRAN - 70, 150, 40)
            if back_button_rect.collidepoint(mouse_pos):
                self.etat = "MENU"
        return True

    def _handle_game_over_events(self, event: pygame.event.Event, mouse_pos: tuple) -> bool:
        if event.type == MOUSEBUTTONDOWN and event.button == 1:
            new_game_btn_rect = pygame.Rect(LARGEUR_ECRAN // 2 - 200, HAUTEUR_ECRAN - 100, 180, 50)
            menu_btn_rect = pygame.Rect(LARGEUR_ECRAN // 2 + 20, HAUTEUR_ECRAN - 100, 180, 50)

            if new_game_btn_rect.collidepoint(mouse_pos):
                self._setup_game()
                self.etat = "GAME"
                self.show_message("Nouvelle partie commencée !")
            elif menu_btn_rect.collidepoint(mouse_pos):
                self.etat = "MENU"
        return True

    def _handle_stats_events(self, event: pygame.event.Event, mouse_pos: tuple) -> bool:
        """Gérer les événements de l'écran des statistiques"""
        if event.type == KEYDOWN and event.key == K_ESCAPE:
            self.etat = "CONNECTED_MENU"
        elif event.type == MOUSEBUTTONDOWN and event.button == 1:
            back_button = Bouton(LARGEUR_ECRAN // 2 - 100, HAUTEUR_ECRAN - 100, 200, 50, "Retour", GRIS, BLANC)
            if back_button.est_clique(mouse_pos, True):
                self.etat = "CONNECTED_MENU"
        return True

    def _setup_game(self) -> None:
        """Configuration de la partie"""
        self.joueurs = []
        self.pyramide = Pyramide()
        self.index_joueur_actuel = 0

        # Créer les joueurs
        if self.mode_jeu == "LOCAL":
            noms_joueurs = self.saisie_nom_joueur.obtenir_noms(self.nb_joueurs)
            for i in range(self.nb_joueurs):
                self.joueurs.append(Joueur(noms_joueurs[i], True, i))
        else:  # VS_AI
            self.joueurs.append(Joueur(self.utilisateur_actuel if self.utilisateur_actuel else "Joueur 1", True, 0))
            for i in range(self.nb_joueurs - 1):
                self.joueurs.append(Joueur(f"IA {i + 1}", False, i + 1))

        # Créer et distribuer les cartes
        couleurs = ["bleu", "rouge", "vert", "jaune", "violet"]
        all_cartes = []

        for couleur in couleurs:
            count = 8 if couleur == "bleu" else 7
            for _ in range(count):
                all_cartes.append(Carte(couleur))

        random.shuffle(all_cartes)

        # Distribution équitable
        cartes_par_joueur = len(all_cartes) // len(self.joueurs)
        index_carte = 0
        for joueur in self.joueurs:
            for _ in range(cartes_par_joueur):
                if index_carte < len(all_cartes):
                    joueur.ajouter_carte(all_cartes[index_carte])
                    index_carte += 1

        # Arranger les cartes
        for joueur in self.joueurs:
            joueur.arranger_cartes()

    def _next_player(self) -> None:
        """Passer au joueur suivant"""
        joueurs_actifs = [p for p in self.joueurs if p.a_des_cartes()]
        joueurs_avec_mouvements = []

        # Vérifier quels joueurs peuvent encore jouer
        for joueur in joueurs_actifs:
            peut_jouer = False
            for carte in joueur.cartes:
                if self.pyramide.get_positions_valides(carte):
                    peut_jouer = True
                    break
            if peut_jouer:
                joueurs_avec_mouvements.append(joueur)

        # Si aucun joueur ne peut jouer ou s'il ne reste qu'un joueur actif
        if not joueurs_avec_mouvements or len(joueurs_actifs) <= 1:
            self._end_game()
            return

        # Passer au joueur suivant qui peut jouer
        attempts = 0
        while attempts < len(self.joueurs):
            self.index_joueur_actuel = (self.index_joueur_actuel + 1) % len(self.joueurs)
            joueur_actuel = self.joueurs[self.index_joueur_actuel]

            # Vérifier si le joueur peut jouer
            if joueur_actuel in joueurs_avec_mouvements:
                return
            attempts += 1

        # Si on arrive ici, personne ne peut jouer
        self._end_game()

    def _end_game(self) -> None:
        """Terminer la partie"""
        # Ajouter les points de pénalité pour les cartes restantes
        for joueur in self.joueurs:
            if not joueur.elimine and joueur.a_des_cartes():
                joueur.points_penalite += len(joueur.cartes)

        # Trouver le gagnant (celui avec le moins de points de pénalité)
        gagnant = min(self.joueurs, key=lambda p: p.points_penalite)

        # Mettre à jour les statistiques dans la base de données si un utilisateur est connecté
        if self.utilisateur_actuel and self.mode_jeu == "VS_AI":
            joueur = next(p for p in self.joueurs if p.nom == self.utilisateur_actuel)
            a_gagné = joueur == gagnant
            self.bd.maj_stats(self.utilisateur_actuel, a_gagné)

            # Message de victoire/défaite
            if a_gagné:
                self.show_message(f"Félicitations ! Vous avez gagné avec {joueur.points_penalite} points de pénalité !")
            else:
                self.show_message(f"Dommage... Vous avez perdu avec {joueur.points_penalite} points de pénalité.")

        self.etat = "GAME_OVER"

    def draw(self, surface: pygame.Surface) -> None:
        """Dessiner l'interface"""
        # Afficher l'image de fond au lieu du fond blanc
        if self.fond_image:
            surface.blit(self.fond_image, (0, 0))
        else:
            surface.fill(BLANC)

        if self.etat == "MENU":
            self._draw_menu(surface)
        elif self.etat == "CONNECTED_MENU":
            self._draw_connected_menu(surface)
        elif self.etat == "PLAYER_COUNT":
            self._draw_player_count(surface)
        elif self.etat == "LOGIN":
            self._draw_login(surface)
        elif self.etat == "REGISTER":
            self._draw_register(surface)
        elif self.etat == "RULES":
            self._draw_rules(surface)
        elif self.etat == "GAME":
            self._draw_game(surface)
        elif self.etat == "GAME_OVER":
            self._draw_game_over(surface)
        elif self.etat == "STATS":
            self._draw_stats(surface)

        # Messages temporaires
        if self.message and pygame.time.get_ticks() < self.timer_message:
            self._draw_message(surface)

    def _draw_message(self, surface: pygame.Surface) -> None:
        font = pygame.font.Font(None, 28)
        text = font.render(self.message, True, BLANC)
        text_rect = text.get_rect(center=(LARGEUR_ECRAN // 2, 30))

        # Fond semi-transparent plus grand
        bg_rect = text_rect.inflate(40, 20)
        bg_surface = pygame.Surface((bg_rect.width, bg_rect.height))
        bg_surface.set_alpha(200)  # Plus opaque pour une meilleure lisibilité
        bg_surface.fill(BLEU_FONCE)
        surface.blit(bg_surface, bg_rect)
        surface.blit(text, text_rect)

    def _draw_menu(self, surface: pygame.Surface) -> None:
        """Dessiner le menu principal avec nouveau style"""
        # Titre avec effet d'ombre
        title_font = pygame.font.Font(None, 96)
        shadow_offset = 3

        # Ombre du titre
        shadow_text = title_font.render("Penguin Party", True, GRIS)
        shadow_rect = shadow_text.get_rect(center=(LARGEUR_ECRAN // 2 + shadow_offset, 150 + shadow_offset))
        surface.blit(shadow_text, shadow_rect)

        # Titre principal
        title_text = title_font.render("Penguin Party", True, BLEU)
        title_rect = title_text.get_rect(center=(LARGEUR_ECRAN // 2, 150))
        surface.blit(title_text, title_rect)

        # Boutons
        for btn in self.boutons_menu:
            btn.draw(surface)

    def _draw_connected_menu(self, surface: pygame.Surface) -> None:
        """Dessiner le menu connecté"""
        # Titre de bienvenue
        title_font = pygame.font.Font(None, 64)
        title_text = title_font.render(f"Bienvenue, {self.utilisateur_actuel} !", True, BLEU)
        title_rect = title_text.get_rect(center=(LARGEUR_ECRAN // 2, 150))
        surface.blit(title_text, title_rect)

        # Sous-titre
        subtitle_font = pygame.font.Font(None, 32)
        subtitle_text = subtitle_font.render("Que souhaitez-vous faire ?", True, BLEU)
        subtitle_rect = subtitle_text.get_rect(center=(LARGEUR_ECRAN // 2, 220))
        surface.blit(subtitle_text, subtitle_rect)

        # Boutons
        for btn in self.boutons_menu_connecte:
            btn.draw(surface)

    def _draw_stats(self, surface: pygame.Surface) -> None:
        """Dessiner l'écran des statistiques"""
        # Titre
        title_font = pygame.font.Font(None, 48)
        title_text = title_font.render(f"Statistiques de {self.utilisateur_actuel}", True, BLEU)
        title_rect = title_text.get_rect(center=(LARGEUR_ECRAN // 2, 100))
        surface.blit(title_text, title_rect)

        if self.stats_joueur:
            stats_font = pygame.font.Font(None, 36)
            y_pos = 200

            # Afficher les statistiques
            stats = [
                f"Parties jouées : {self.stats_joueur['total_parties']}",
                f"Victoires : {self.stats_joueur['nb_victoires']}",
                f"Défaites : {self.stats_joueur['nb_defaites']}",
                f"Ratio de victoire : {(self.stats_joueur['nb_victoires'] / max(1, self.stats_joueur['total_parties']) * 100):.1f}%"
            ]

            for stat in stats:
                text = stats_font.render(stat, True, NOIR)
                rect = text.get_rect(center=(LARGEUR_ECRAN // 2, y_pos))
                surface.blit(text, rect)
                y_pos += 50

        # Bouton retour
        back_button = Bouton(LARGEUR_ECRAN // 2 - 100, HAUTEUR_ECRAN - 100, 200, 50, "Retour", GRIS, BLANC)
        back_button.draw(surface)

    def _draw_player_count(self, surface: pygame.Surface) -> None:
        """Dessiner l'écran de sélection du nombre de joueurs"""
        # Titre principal
        title_font = pygame.font.Font(None, 48)
        title_text = title_font.render("Choisir le nombre de joueurs", True, NOIR)
        title_rect = title_text.get_rect(center=(LARGEUR_ECRAN // 2, 80))
        surface.blit(title_text, title_rect)

        # Afficher le mode de jeu
        mode_text = f"Mode: {'Partie Locale' if self.mode_jeu == 'LOCAL' else 'Contre IA'}"
        mode_surface = pygame.font.Font(None, 36).render(mode_text, True, BLEU)
        mode_rect = mode_surface.get_rect(center=(LARGEUR_ECRAN // 2, 130))
        surface.blit(mode_surface, mode_rect)

        if self.utilisateur_actuel:
            user_text = f"Connecté: {self.utilisateur_actuel}"
            user_surface = pygame.font.Font(None, 28).render(user_text, True, VERT)
            user_rect = user_surface.get_rect(center=(LARGEUR_ECRAN // 2, 160))
            surface.blit(user_surface, user_rect)

        # Zone de sélection du nombre de joueurs
        select_text = pygame.font.Font(None, 36).render("Nombre de joueurs:", True, NOIR)
        select_rect = select_text.get_rect(center=(LARGEUR_ECRAN // 2, 220))
        surface.blit(select_text, select_rect)

        # Boutons de sélection du nombre de joueurs
        button_y = 260
        for i, btn in enumerate(self.boutons_nb_joueurs[:3]):
            btn.rect.y = button_y
            if i + 2 == self.nb_joueurs:
                btn.color = VERT
            else:
                btn.color = GRIS
            btn.draw(surface)

        # Champs de saisie des noms en mode local
        if self.mode_jeu == "LOCAL":
            name_section_y = 320

            # Titre de la section des noms
            names_title = pygame.font.Font(None, 36).render("Noms des joueurs:", True, NOIR)
            names_title_rect = names_title.get_rect(center=(LARGEUR_ECRAN // 2, name_section_y))
            surface.blit(names_title, names_title_rect)

            # Fond pour la zone de saisie des noms
            input_zone_height = self.nb_joueurs * 45 + 20
            input_zone_rect = pygame.Rect(
                LARGEUR_ECRAN // 2 - 200,
                name_section_y + 20,
                400,
                input_zone_height
            )
            pygame.draw.rect(surface, GRIS_CLAIR, input_zone_rect)
            pygame.draw.rect(surface, GRIS, input_zone_rect, 2)

            input_font = pygame.font.Font(None, 32)
            for i in range(self.nb_joueurs):
                y_pos = name_section_y + 30 + (i * 45)

                # Label du joueur
                label = f"Joueur {i + 1}:"
                label_surface = input_font.render(label, True, NOIR)
                surface.blit(label_surface, (LARGEUR_ECRAN // 2 - 180, y_pos + 5))

                # Champ de saisie
                input_rect = pygame.Rect(LARGEUR_ECRAN // 2 - 80, y_pos, 250, 35)
                pygame.draw.rect(surface, BLANC, input_rect)
                pygame.draw.rect(surface,
                                 NOIR if i == self.saisie_nom_joueur.index_actif else GRIS,
                                 input_rect, 2)

                # Texte du champ
                nom = self.saisie_nom_joueur.noms[i]
                placeholder = f"Nom du Joueur {i + 1}"
                text = nom if nom else placeholder
                text_color = NOIR if nom else GRIS
                text_surface = input_font.render(text, True, text_color)
                text_rect = text_surface.get_rect(left=input_rect.left + 10, centery=input_rect.centery)
                surface.blit(text_surface, text_rect)

            # Bouton Commencer - Positionné juste après la zone de saisie des noms
            start_button_y = name_section_y + input_zone_height + 40
        else:
            # En mode VS_AI, le bouton est placé plus bas
            start_button_y = HAUTEUR_ECRAN - 100

        # Bouton Commencer
        self.boutons_nb_joueurs[3].rect.y = start_button_y
        self.boutons_nb_joueurs[3].draw(surface)

        # Instructions
        info_text = pygame.font.Font(None, 24).render(
            "Saisissez les noms des joueurs puis cliquez sur Commencer" if self.mode_jeu == "LOCAL"
            else "Sélectionnez le nombre de joueurs puis cliquez sur Commencer",
            True, NOIR)
        info_rect = info_text.get_rect(center=(LARGEUR_ECRAN // 2, self.boutons_nb_joueurs[3].rect.bottom + 30))
        surface.blit(info_text, info_rect)

    def _draw_login(self, surface: pygame.Surface) -> None:
        # Fond semi-transparent pour toute la zone de login
        login_bg = pygame.Surface((500, 400))
        login_bg.set_alpha(180)
        login_bg.fill(BLANC)
        login_bg_rect = login_bg.get_rect(center=(LARGEUR_ECRAN // 2, HAUTEUR_ECRAN // 2))
        surface.blit(login_bg, login_bg_rect)

        title_font = pygame.font.Font(None, 48)
        title_text = title_font.render("Connexion", True, NOIR)
        title_rect = title_text.get_rect(center=(LARGEUR_ECRAN // 2, HAUTEUR_ECRAN // 4))
        surface.blit(title_text, title_rect)

        input_font = pygame.font.Font(None, 32)

        # Nom d'utilisateur
        label = input_font.render("Nom d'utilisateur:", True, NOIR)
        surface.blit(label, (LARGEUR_ECRAN // 2 - 200, HAUTEUR_ECRAN // 2 - 50))

        pygame.draw.rect(surface, BLANC, (LARGEUR_ECRAN // 2 - 200, HAUTEUR_ECRAN // 2 - 20, 400, 40))
        pygame.draw.rect(surface, NOIR if self.saisie_connexion["actif"] == "pseudo" else GRIS,
                         (LARGEUR_ECRAN // 2 - 200, HAUTEUR_ECRAN // 2 - 20, 400, 40), 2)

        username_text = input_font.render(self.saisie_connexion["pseudo"], True, NOIR)
        surface.blit(username_text, (LARGEUR_ECRAN // 2 - 190, HAUTEUR_ECRAN // 2 - 10))

        # Mot de passe
        label = input_font.render("Mot de passe:", True, NOIR)
        surface.blit(label, (LARGEUR_ECRAN // 2 - 200, HAUTEUR_ECRAN // 2 + 40))

        pygame.draw.rect(surface, BLANC, (LARGEUR_ECRAN // 2 - 200, HAUTEUR_ECRAN // 2 + 70, 400, 40))
        pygame.draw.rect(surface, NOIR if self.saisie_connexion["actif"] == "mdp" else GRIS,
                         (LARGEUR_ECRAN // 2 - 200, HAUTEUR_ECRAN // 2 + 70, 400, 40), 2)

        password_text = input_font.render("*" * len(self.saisie_connexion["mdp"]), True, NOIR)
        surface.blit(password_text, (LARGEUR_ECRAN // 2 - 190, HAUTEUR_ECRAN // 2 + 80))

        # Instructions avec fond semi-transparent
        info_font = pygame.font.Font(None, 24)
        info_text = info_font.render("Compte de test: test/test123 | Entrée: Se connecter | Échap: Retour", True, NOIR)
        info_rect = info_text.get_rect(center=(LARGEUR_ECRAN // 2, HAUTEUR_ECRAN - 50))

        info_bg = pygame.Surface((info_rect.width + 20, info_rect.height + 10))
        info_bg.set_alpha(180)
        info_bg.fill(BLANC)
        info_bg_rect = info_bg.get_rect(center=(LARGEUR_ECRAN // 2, HAUTEUR_ECRAN - 50))
        surface.blit(info_bg, info_bg_rect)
        surface.blit(info_text, info_rect)

    def _draw_rules(self, surface: pygame.Surface) -> None:
        """Dessiner l'écran des règles - Style 11.py exact"""
        title_font = pygame.font.Font(None, 48)
        title_text = title_font.render("Règles du Jeu", True, NOIR)
        title_rect = title_text.get_rect(center=(LARGEUR_ECRAN // 2, 50))
        surface.blit(title_text, title_rect)

        rules_font = pygame.font.Font(None, 24)
        rules = [
            "Objectif : Avoir le moins de points de pénalité à la fin de la partie.",
            "",
            "Déroulement du jeu :",
            "- Construisez ensemble une pyramide de 8 étages.",
            "- À votre tour, placez une carte de votre main dans la pyramide.",
            "- La carte doit correspondre à la couleur d'une des cartes juste en dessous.",
            "- Si vous ne pouvez pas jouer, vous pouvez passer ou abandonner.",
            "- Si vous abandonnez, vous recevez autant de points que de cartes en main.",
            "- Si vous placez toutes vos cartes, vous retirez 2 points de pénalité.",
            "",
            "La pyramide :",
            "- La base comporte 8 cartes.",
            "- Chaque étage au-dessus comporte une carte de moins.",
            "- Pour placer une carte, elle doit reposer sur 2 cartes adjacentes.",
            "- La couleur de la carte doit correspondre à au moins une des cartes du dessous.",
            "",
            "Fin de partie :",
            "- La partie se termine quand tous les joueurs ont joué ou sont éliminés.",
            "- Le joueur avec le moins de points de pénalité gagne."
        ]

        y = 100
        for line in rules:
            rule_text = rules_font.render(line, True, NOIR)
            surface.blit(rule_text, (LARGEUR_ECRAN // 2 - 300, y))
            y += 30

        # Bouton retour
        back_button = Bouton(LARGEUR_ECRAN // 2 - 75, HAUTEUR_ECRAN - 70, 150, 40, "Retour", GRIS, BLANC)
        back_button.draw(surface)

    def _draw_game(self, surface: pygame.Surface) -> None:
        """Dessiner l'écran de jeu"""
        # Dessiner la pyramide
        self.pyramide.draw(surface, self.images)

        if not self.joueurs:
            return

        joueur_actuel = self.joueurs[self.index_joueur_actuel]

        # En mode local, dessiner les cartes de tous les joueurs
        if self.mode_jeu == "LOCAL":
            for joueur in self.joueurs:
                if joueur.cartes_visible:
                    for carte in joueur.cartes:
                        carte.draw(surface, self.images)
        else:
            # En mode VS_AI, ne dessiner que les cartes du joueur principal
            for joueur in self.joueurs:
                if joueur.position_joueur == 0:
                    for carte in joueur.cartes:
                        carte.draw(surface, self.images)

        # Mettre en évidence les positions valides si une carte est déplacée
        if joueur_actuel.est_humain and (self.mode_jeu == "LOCAL" or joueur_actuel.position_joueur == 0):
            for carte in joueur_actuel.cartes:
                if carte.dragging:
                    self.pyramide.mettre_en_evidence_positions_valides(surface, carte)

        # Informations des joueurs
        self._draw_player_info(surface)

        # Dessiner les boutons de jeu
        for btn in self.boutons_jeu:
            btn.draw(surface)

        # Indicateur de tour
        turn_font = pygame.font.Font(None, 32)
        if joueur_actuel.a_des_cartes():
            turn_text = turn_font.render(f"Tour de {joueur_actuel.nom}", True, ROUGE)
            text_rect = turn_text.get_rect(center=(LARGEUR_ECRAN // 2, 20))

            # Fond semi-transparent pour le texte
            bg_rect = text_rect.inflate(20, 10)
            bg_surface = pygame.Surface((bg_rect.width, bg_rect.height))
            bg_surface.set_alpha(180)
            bg_surface.fill(BLANC)
            surface.blit(bg_surface, bg_rect)
            surface.blit(turn_text, text_rect)

    def _draw_player_info(self, surface: pygame.Surface) -> None:
        """Dessiner les informations des joueurs"""
        player_font = pygame.font.Font(None, 32)
        score_font = pygame.font.Font(None, 24)

        # Positions des informations des joueurs selon leur position
        positions_informations = [
            (LARGEUR_ECRAN // 2, HAUTEUR_ECRAN - 180),  # Joueur en bas
            (20, HAUTEUR_ECRAN // 2),  # Joueur à gauche
            (LARGEUR_ECRAN // 2, 50),  # Joueur en haut
            (LARGEUR_ECRAN - 150, HAUTEUR_ECRAN // 2)  # Joueur à droite
        ]

        for joueur in self.joueurs:
            pos = positions_informations[joueur.position_joueur]
            est_actuel = joueur == self.joueurs[self.index_joueur_actuel]

            # Fond semi-transparent pour les informations
            hauteur_info = 90
            largeur_info = 200
            rect_info = pygame.Rect(pos[0] - largeur_info // 2, pos[1] - 10, largeur_info, hauteur_info)

            if joueur.position_joueur == 1:  # Ajustement pour le joueur de gauche
                rect_info.x = pos[0]
            elif joueur.position_joueur == 3:  # Ajustement pour le joueur de droite
                rect_info.x = pos[0] - largeur_info

            bg_surface = pygame.Surface((largeur_info, hauteur_info))
            bg_surface.set_alpha(180)
            bg_surface.fill(BLANC)
            surface.blit(bg_surface, rect_info)

            # Nom du joueur
            text_color = BLEU if est_actuel else NOIR
            player_text = player_font.render(joueur.nom, True, text_color)
            text_rect = player_text.get_rect(center=(rect_info.centerx, rect_info.y + 20))
            surface.blit(player_text, text_rect)

            # Score
            score_text = score_font.render(f"Pénalités : {joueur.points_penalite}", True, NOIR)
            score_rect = score_text.get_rect(center=(rect_info.centerx, rect_info.y + 45))
            surface.blit(score_text, score_rect)

            # Nombre de cartes
            cards_text = score_font.render(f"Cartes : {len(joueur.cartes)}", True, NOIR)
            cards_rect = cards_text.get_rect(center=(rect_info.centerx, rect_info.y + 70))
            surface.blit(cards_text, cards_rect)

            # Statut
            if joueur.elimine:
                status_text = score_font.render("ÉLIMINÉ", True, ROUGE)
                status_rect = status_text.get_rect(center=(rect_info.centerx, rect_info.y + 95))
                surface.blit(status_text, status_rect)
            elif est_actuel:
                status_text = score_font.render("À JOUER", True, VERT)
                status_rect = status_text.get_rect(center=(rect_info.centerx, rect_info.y + 95))
                surface.blit(status_text, status_rect)

    def _draw_game_over(self, surface: pygame.Surface) -> None:
        """Dessiner l'écran de fin de partie - Style 11.py exact"""
        title_font = pygame.font.Font(None, 64)
        title_text = title_font.render("Partie Terminée !", True, NOIR)
        title_rect = title_text.get_rect(center=(LARGEUR_ECRAN // 2, 100))
        surface.blit(title_text, title_rect)

        if self.joueurs:
            # Trouver le gagnant
            gagnant = min(self.joueurs, key=lambda p: p.points_penalite)

            winner_font = pygame.font.Font(None, 48)
            winner_text = winner_font.render(f"Gagnant : {gagnant.nom} ({gagnant.points_penalite} points)", True, BLEU)
            winner_rect = winner_text.get_rect(center=(LARGEUR_ECRAN // 2, 200))
            surface.blit(winner_text, winner_rect)

            # Afficher les scores de tous les joueurs
            score_font = pygame.font.Font(None, 36)
            y = 300
            for joueur in sorted(self.joueurs, key=lambda p: p.points_penalite):
                color = BLEU if joueur == gagnant else NOIR
                score_text = score_font.render(f"{joueur.nom} : {joueur.points_penalite} points", True, color)
                score_rect = score_text.get_rect(center=(LARGEUR_ECRAN // 2, y))
                surface.blit(score_text, score_rect)
                y += 50

        # Boutons
        new_game_btn = Bouton(LARGEUR_ECRAN // 2 - 200, HAUTEUR_ECRAN - 100, 180, 50, "Nouvelle Partie", GRIS, BLANC)
        menu_btn = Bouton(LARGEUR_ECRAN // 2 + 20, HAUTEUR_ECRAN - 100, 180, 50, "Menu Principal", GRIS, BLANC)

        new_game_btn.draw(surface)
        menu_btn.draw(surface)

    def _draw_register(self, surface: pygame.Surface) -> None:
        # Fond semi-transparent pour toute la zone d'inscription
        register_bg = pygame.Surface((500, 500))
        register_bg.set_alpha(180)
        register_bg.fill(BLANC)
        register_bg_rect = register_bg.get_rect(center=(LARGEUR_ECRAN // 2, HAUTEUR_ECRAN // 2))
        surface.blit(register_bg, register_bg_rect)

        title_font = pygame.font.Font(None, 48)
        title_text = title_font.render("Inscription", True, NOIR)
        title_rect = title_text.get_rect(center=(LARGEUR_ECRAN // 2, HAUTEUR_ECRAN // 4))
        surface.blit(title_text, title_rect)

        input_font = pygame.font.Font(None, 32)

        # Nom d'utilisateur
        label = input_font.render("Nom d'utilisateur:", True, NOIR)
        surface.blit(label, (LARGEUR_ECRAN // 2 - 200, HAUTEUR_ECRAN // 2 - 100))

        pygame.draw.rect(surface, BLANC, (LARGEUR_ECRAN // 2 - 200, HAUTEUR_ECRAN // 2 - 70, 400, 40))
        pygame.draw.rect(surface, NOIR if self.saisie_inscription["actif"] == "pseudo" else GRIS,
                         (LARGEUR_ECRAN // 2 - 200, HAUTEUR_ECRAN // 2 - 70, 400, 40), 2)

        username_text = input_font.render(self.saisie_inscription["pseudo"], True, NOIR)
        surface.blit(username_text, (LARGEUR_ECRAN // 2 - 190, HAUTEUR_ECRAN // 2 - 60))

        # Mot de passe
        label = input_font.render("Mot de passe:", True, NOIR)
        surface.blit(label, (LARGEUR_ECRAN // 2 - 200, HAUTEUR_ECRAN // 2))

        pygame.draw.rect(surface, BLANC, (LARGEUR_ECRAN // 2 - 200, HAUTEUR_ECRAN // 2 + 30, 400, 40))
        pygame.draw.rect(surface, NOIR if self.saisie_inscription["actif"] == "mdp" else GRIS,
                         (LARGEUR_ECRAN // 2 - 200, HAUTEUR_ECRAN // 2 + 30, 400, 40), 2)

        password_text = input_font.render("*" * len(self.saisie_inscription["mdp"]), True, NOIR)
        surface.blit(password_text, (LARGEUR_ECRAN // 2 - 190, HAUTEUR_ECRAN // 2 + 40))

        # Confirmer mot de passe
        label = input_font.render("Confirmer mot de passe:", True, NOIR)
        surface.blit(label, (LARGEUR_ECRAN // 2 - 200, HAUTEUR_ECRAN // 2 + 100))

        pygame.draw.rect(surface, BLANC, (LARGEUR_ECRAN // 2 - 200, HAUTEUR_ECRAN // 2 + 130, 400, 40))
        pygame.draw.rect(surface, NOIR if self.saisie_inscription["actif"] == "confirmer_mdp" else GRIS,
                         (LARGEUR_ECRAN // 2 - 200, HAUTEUR_ECRAN // 2 + 130, 400, 40), 2)

        confirm_text = input_font.render("*" * len(self.saisie_inscription["confirmer_mdp"]), True, NOIR)
        surface.blit(confirm_text, (LARGEUR_ECRAN // 2 - 190, HAUTEUR_ECRAN // 2 + 140))

        # Instructions
        info_font = pygame.font.Font(None, 24)
        info_text = info_font.render("Entrée: S'inscrire | Tab: Changer de champ | Échap: Retour", True, NOIR)
        info_rect = info_text.get_rect(center=(LARGEUR_ECRAN // 2, HAUTEUR_ECRAN - 50))
        surface.blit(info_text, info_rect)
