#!/usr/bin/env python3
"""
Penguin Party - Jeu de cartes
Point d'entrée principal du jeu
"""
from jeux import Jeu
import pygame
import sys

from objet import LARGEUR_ECRAN, HAUTEUR_ECRAN

def main():
    """Fonction principale du jeu"""
    try:
        # Initialisation de pygame
        pygame.init()
        ecran = pygame.display.set_mode((LARGEUR_ECRAN, HAUTEUR_ECRAN))
        pygame.display.set_caption("Penguin Party")

        jeu = Jeu()
        en_cours = True
        while en_cours:
            for evenement in pygame.event.get():
                if not jeu.handle_event(evenement):
                    en_cours = False
            jeu.draw(ecran)
            pygame.display.flip()
            jeu.horloge.tick(jeu.FPS)

    except Exception as erreur:
        print(f"Erreur dans le jeu : {erreur}")
        import traceback
        traceback.print_exc()
    finally:
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    main()