"""
objets_jeu.py - Classes principales du jeu Penguin Party
Contient les classes Bouton, Carte, Pyramide et Joueur
"""

import pygame
import random
from typing import List, Tuple, Optional

# Constantes pour définir les dimensions de l'écran et des cartes
LARGEUR_ECRAN = 1024
HAUTEUR_ECRAN = 630
LARGEUR_CARTE = 80
HAUTEUR_CARTE = 120

# Définition des couleurs utilisées dans le jeu
BLANC = (255, 255, 255)
NOIR = (0, 0, 0)
GRIS = (200, 200, 200)
GRIS_CLAIR = (240, 240, 240)
BLEU = (0, 0, 255)
ROUGE = (255, 0, 0)
VERT = (0, 255, 0)
JAUNE = (255, 255, 0)
VIOLET = (128, 0, 128)
BLEU_FONCE = (0, 0, 139)
ORANGE = (255, 165, 0)
ROUGE_FONCE = (139, 0, 0)

# Classe pour gérer les boutons d'interface
class Bouton:
    """Classe pour gérer les boutons de l'interface"""

    def __init__(self, x: int, y: int, largeur: int, hauteur: int, texte: str, couleur: tuple, couleur_survol: tuple):
        self.rect = pygame.Rect(x, y, largeur, hauteur)
        self.couleur = couleur
        self.couleur_survol = couleur_survol
        self.texte = texte
        self.police = pygame.font.Font(None, 32)
        self.survole = False

    def draw(self, surface: pygame.Surface) -> None:
        couleur = self.couleur_survol if self.survole else self.couleur
        pygame.draw.rect(surface, couleur, self.rect)
        pygame.draw.rect(surface, NOIR, self.rect, 2)

        texte_surface = self.police.render(self.texte, True, NOIR)
        texte_rect = texte_surface.get_rect(center=self.rect.center)
        surface.blit(texte_surface, texte_rect)

    def verifier_survol(self, pos: tuple) -> bool:
        self.survole = self.rect.collidepoint(pos)
        return self.survole

    def est_clique(self, pos: tuple, click: bool) -> bool:
        return self.rect.collidepoint(pos) and click

# Classe pour représenter une carte dans le jeu
class Carte:
    """Classe pour représenter une carte de jeu"""

    def __init__(self, couleur: str, x: int = 0, y: int = 0):
        self.couleur = couleur
        self.rect = pygame.Rect(x, y, LARGEUR_CARTE, HAUTEUR_CARTE)
        self.dragging = False
        self.pos_origine = (x, y)
        self.offset_x = 0
        self.offset_y = 0

    def draw(self, surface: pygame.Surface, images: dict) -> None:
        """Dessiner la carte"""
        if self.couleur in images:
            surface.blit(images[self.couleur], self.rect)
        else:
            # Fallback si l'image n'est pas disponible
            pygame.draw.rect(surface, GRIS, self.rect)
            pygame.draw.rect(surface, NOIR, self.rect, 2)
            font = pygame.font.Font(None, 24)
            text = font.render(self.couleur[:4].upper(), True, NOIR)
            text_rect = text.get_rect(center=self.rect.center)
            surface.blit(text, text_rect)

    def est_clique(self, pos: tuple) -> bool:
        """Vérifier si la carte est cliquée et initialiser le drag & drop"""
        if self.rect.collidepoint(pos):
            self.offset_x = self.rect.x - pos[0]
            self.offset_y = self.rect.y - pos[1]
            return True
        return False

    def definir_pos(self, x: int, y: int) -> None:
        """Définir la position de la carte"""
        self.rect.x = x
        self.rect.y = y
        self.pos_origine = (x, y)

    def update_pos(self, pos: tuple) -> None:
        """Mettre à jour la position pendant le drag & drop"""
        if self.dragging:
            self.rect.x = pos[0] + self.offset_x
            self.rect.y = pos[1] + self.offset_y

    def reset_pos(self) -> None:
        """Réinitialiser la position de la carte"""
        self.rect.x, self.rect.y = self.pos_origine
        self.dragging = False

# Classe pour gérer la pyramide de cartes
class Pyramide:
    """Classe pour gérer la pyramide de cartes"""

    def __init__(self):
        # Initialisation de la structure de la pyramide
        self.cartes = []
        self.positions = []
        self.base_width = 8  # Nombre de cartes à la base de la pyramide
        self.total_rows = 8  # Nombre total de rangées
        self.pyramid_x = LARGEUR_ECRAN // 2 - (self.base_width * LARGEUR_CARTE) // 2
        self.pyramid_y = 50
        self._initialize_positions()

    def _initialize_positions(self) -> None:
        """Initialiser les positions de la pyramide"""
        self.positions = []
        for row in range(self.total_rows):
            cartes_in_row = self.base_width - row
            for col in range(cartes_in_row):
                x = self.pyramid_x + col * LARGEUR_CARTE + (row * LARGEUR_CARTE // 2)
                y = self.pyramid_y + row * (HAUTEUR_CARTE // 2)
                self.positions.append({
                    "row": row,
                    "col": col,
                    "x": x,
                    "y": y,
                    "carte": None,
                    "rect": pygame.Rect(x, y, LARGEUR_CARTE, HAUTEUR_CARTE)
                })

    def draw(self, surface: pygame.Surface, images: dict) -> None:
        """Dessiner la pyramide"""
        # Dessiner d'abord les emplacements vides
        for pos in self.positions:
            if pos["carte"] is None:
                pygame.draw.rect(surface, (200, 200, 200, 128), pos["rect"], 1)

        # Dessiner ensuite les cartes pour qu'elles soient au-dessus
        for pos in self.positions:
            if pos["carte"] is not None:
                pos["carte"].draw(surface, images)

    def peut_placer_carte(self, carte: Carte, pos_index: int) -> bool:
        """Vérifier si une carte peut être placée à une position donnée"""
        if pos_index >= len(self.positions) or self.positions[pos_index]["carte"] is not None:
            return False

        pos = self.positions[pos_index]
        row = pos["row"]
        col = pos["col"]

        # Première rangée : placement toujours valide
        if row == 0:
            return True

        # Vérifier si les cartes en dessous sont présentes
        below_left_idx = self._get_index(row - 1, col)
        below_right_idx = self._get_index(row - 1, col + 1)

        if below_left_idx == -1 or below_right_idx == -1:
            return False

        below_left = self.positions[below_left_idx]["carte"]
        below_right = self.positions[below_right_idx]["carte"]

        if below_left is None or below_right is None:
            return False

        # La carte doit correspondre à la couleur de l'une des cartes en dessous
        return carte.couleur == below_left.couleur or carte.couleur == below_right.couleur

    def _get_index(self, row: int, col: int) -> int:
        """Obtenir l'index d'une position dans la pyramide"""
        if row < 0 or col < 0:
            return -1
        for i, pos in enumerate(self.positions):
            if pos["row"] == row and pos["col"] == col:
                return i
        return -1

    def placer_carte(self, carte: Carte, pos_index: int) -> bool:
        """Placer une carte dans la pyramide"""
        if not self.peut_placer_carte(carte, pos_index):
            return False

        pos = self.positions[pos_index]
        carte.definir_pos(pos["x"], pos["y"])
        pos["carte"] = carte
        return True

    def get_positions_valides(self, carte: Carte) -> List[int]:
        """Obtenir toutes les positions valides pour une carte"""
        return [i for i, _ in enumerate(self.positions) if self.peut_placer_carte(carte, i)]

    def mettre_en_evidence_positions_valides(self, surface: pygame.Surface, carte: Carte) -> None:
        """Mettre en évidence les positions valides pour une carte"""
        positions_valides = self.get_positions_valides(carte)
        for idx in positions_valides:
            pos = self.positions[idx]
            # Dessiner un rectangle vert semi-transparent
            s = pygame.Surface((LARGEUR_CARTE, HAUTEUR_CARTE), pygame.SRCALPHA)
            pygame.draw.rect(s, (0, 255, 0, 128), s.get_rect(), 0)
            surface.blit(s, (pos["x"], pos["y"]))
            # Dessiner le contour
            pygame.draw.rect(surface, (0, 255, 0), pos["rect"], 3)

# Classe pour gérer un joueur
class Joueur:
    """Classe pour représenter un joueur"""

    def __init__(self, nom: str, est_humain: bool = True, position_joueur: int = 0):
        # Initialisation des attributs du joueur
        self.nom = nom
        self.est_humain = est_humain
        self.cartes = []
        self.points_penalite = 0
        self.elimine = False
        self.position_joueur = position_joueur
        self.cartes_visible = est_humain  # Les cartes sont visibles seulement pour les joueurs humains

    def ajouter_carte(self, carte: Carte) -> None:
        """Ajouter une carte au joueur"""
        self.cartes.append(carte)

    def retirer_carte(self, carte: Carte) -> bool:
        """Retirer une carte du joueur"""
        if carte in self.cartes:
            self.cartes.remove(carte)
            return True
        return False

    def ajouter_penalite(self, points: int) -> None:
        """Ajouter des points de pénalité au joueur"""
        self.points_penalite += points

    def a_des_cartes(self) -> bool:
        """Vérifier si le joueur a encore des cartes"""
        return len(self.cartes) > 0 and not self.elimine

    def arranger_cartes(self) -> None:
        """Arranger les cartes selon la position du joueur sur l'écran"""
        espacement_carte = LARGEUR_CARTE + 20  # Augmentation de l'espacement entre les cartes

        if self.position_joueur == 0:  # Joueur principal en bas
            start_x = LARGEUR_ECRAN // 2 - (len(self.cartes) * espacement_carte) // 2
            start_y = HAUTEUR_ECRAN - 150
            for i, carte in enumerate(self.cartes):
                x = start_x + i * espacement_carte
                y = start_y
                carte.definir_pos(x, y)

        elif self.position_joueur == 1:  # Joueur à gauche
            start_x = 20
            start_y = HAUTEUR_ECRAN // 2 - (len(self.cartes) * 40) // 2  # Espacement vertical
            for i, carte in enumerate(self.cartes):
                x = start_x
                y = start_y + i * 40
                carte.definir_pos(x, y)

        elif self.position_joueur == 2:  # Joueur en haut
            start_x = LARGEUR_ECRAN // 2 - (len(self.cartes) * espacement_carte) // 2
            start_y = 20
            for i, carte in enumerate(self.cartes):
                x = start_x + i * espacement_carte
                y = start_y
                carte.definir_pos(x, y)

        elif self.position_joueur == 3:  # Joueur à droite
            start_x = LARGEUR_ECRAN - LARGEUR_CARTE - 20
            start_y = HAUTEUR_ECRAN // 2 - (len(self.cartes) * 40) // 2  # Espacement vertical
            for i, carte in enumerate(self.cartes):
                x = start_x
                y = start_y + i * 40
                carte.definir_pos(x, y)

    def jouer_contre_ia(self, pyramide: Pyramide) -> Optional[Tuple[Carte, int]]:
        """Action de jeu pour un joueur IA"""
        if not self.a_des_cartes() or self.est_humain:
            return None

        # Stratégie simple : jouer la première carte possible
        for carte in self.cartes:
            positions_valides = pyramide.get_positions_valides(carte)
            if positions_valides:
                # Choisir la position la plus basse disponible pour une meilleure stratégie
                position_choisie = min(positions_valides)
                return carte, position_choisie
        return None

# Fonction pour charger les images des cartes
def charger_images():
    """Charger et créer les images des cartes"""
    images = {}
    try:
        # Chargement des images pour les couleurs prédéfinies
        couleurs = ["bleu", "rouge", "vert", "jaune", "violet"]
        for couleur in couleurs:
            try:
                images[couleur] = pygame.image.load(f"{couleur}.jpg").convert_alpha()
                images[couleur] = pygame.transform.scale(images[couleur], (LARGEUR_CARTE, HAUTEUR_CARTE))
            except pygame.error:
                # Création d'une image de remplacement en cas d'erreur
                img = pygame.Surface((LARGEUR_CARTE, HAUTEUR_CARTE))
                color_map = {"bleu": BLEU, "rouge": ROUGE, "vert": VERT, "jaune": JAUNE, "violet": VIOLET}
                img.fill(color_map[couleur])
                pygame.draw.rect(img, NOIR, (0, 0, LARGEUR_CARTE, HAUTEUR_CARTE), 2)

                # Ajouter un texte de remplacement
                police = pygame.font.Font(None, 24)
                color_text = couleur[:4].upper()
                text_color = BLANC if couleur != "jaune" else NOIR
                text = police.render(color_text, True, text_color)
                text_rect = text.get_rect(center=(LARGEUR_CARTE // 2, HAUTEUR_CARTE // 2))
                img.blit(text, text_rect)
                images[couleur] = img

        # Création d'une image pour le dos des cartes
        images["back"] = pygame.Surface((LARGEUR_CARTE, HAUTEUR_CARTE))
        images["back"].fill(GRIS)
        pygame.draw.rect(images["back"], NOIR, (0, 0, LARGEUR_CARTE, HAUTEUR_CARTE), 2)
        back_text = pygame.font.Font(None, 20).render("PENGUIN", True, NOIR)
        back_rect = back_text.get_rect(center=(LARGEUR_CARTE // 2, HAUTEUR_CARTE // 2))
        images["back"].blit(back_text, back_rect)

    except Exception as e:
        print(f"Erreur lors du chargement des images: {e}")

    return images
