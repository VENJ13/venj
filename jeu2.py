
import pygame
import random

# Initialisation de Pygame
pygame.init()

# Dimensions de la fenêtre
LARGEUR, HAUTEUR = 800, 600
fenetre = pygame.display.set_mode((LARGEUR, HAUTEUR ))
pygame.display.set_caption("Jeu - Évite les obstacles")

# Couleurs
BLANC = (255, 255, 255)
ROUGE = (255, 0, 0)
BLEU = (0, 0, 255)
NOIR = (0,0,0)
# Joueur
joueur_largeur = 50
joueur_hauteur = 50
joueur_x = LARGEUR // 2
joueur_y = HAUTEUR - joueur_hauteur - 10
joueur_vitesse = 5

# Obstacles
obstacle_largeur = 50
obstacle_hauteur = 50
obstacle_x = random.randint(0, LARGEUR - obstacle_largeur)
obstacle_y = -obstacle_hauteur
obstacle_vitesse = 5

# Police d'affichage
police = pygame.font.Font(None, 36)

# Boucle du jeu
clock = pygame.time.Clock()
score = 0
jeu_en_cours = True

while jeu_en_cours:
    # Gestion des événements
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            jeu_en_cours = False

    # Déplacement du joueur
    touches = pygame.key.get_pressed()
    if touches[pygame.K_LEFT] and joueur_x > 0:
        joueur_x -= joueur_vitesse
    if touches[pygame.K_RIGHT] and joueur_x < LARGEUR - joueur_largeur:
        joueur_x += joueur_vitesse

    # Déplacement de l'obstacle
    obstacle_y += obstacle_vitesse

    # Réinitialisation de l'obstacle quand il sort de l'écran
    if obstacle_y > HAUTEUR:
        obstacle_y = -obstacle_hauteur
        obstacle_x = random.randint(0, LARGEUR - obstacle_largeur)
        score += 1  # Augmentation du score

    # Vérification de la collision
    if (joueur_x < obstacle_x + obstacle_largeur and
        joueur_x + joueur_largeur > obstacle_x and
        joueur_y < obstacle_y + obstacle_hauteur and
        joueur_y + joueur_hauteur > obstacle_y):
        print("Game Over ! Score final :", score)
        jeu_en_cours = False

    # Affichage des éléments
    fenetre.fill(NOIR)
    pygame.draw.rect(fenetre, BLEU, (joueur_x, joueur_y, joueur_largeur, joueur_hauteur))  # Joueur
    pygame.draw.rect(fenetre, ROUGE, (obstacle_x, obstacle_y, obstacle_largeur, obstacle_hauteur))  # Obstacle

    # Affichage du score
    texte_score = police.render(f"Score : {score}", True, (0, 0, 0))
    fenetre.blit(texte_score, (10, 10))

    pygame.display.flip()
    clock.tick(30)  # Limite de FPS

pygame.quit()
