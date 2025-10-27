import pygame
import subprocess  # Pour exécuter un fichier
import tkinter as tk
from tkinter import filedialog
import threading  # Import du module pour exécuter en parallèle
import sys
import queue
import time

import maingenalg
import jeu


pygame.init()

# Initialisation du module mixer pour la musique
pygame.mixer.init()
musique_active = True
# Charger la musique de fond
pygame.mixer.music.load("sons/Tokyo-Drift.mp3")

# Définir le volume (entre 0.0 et 1.0)
pygame.mixer.music.set_volume(0.5)

# Lancer la lecture en boucle infinie
pygame.mixer.music.play(-1)  # -1 signifie "boucle infinie"

# Son pour les clics
son_click = pygame.mixer.Sound("sons/click.mp3")  # Remplace par le bon chemin
son_click.set_volume(0.1)  # Volume entre 0.0 et 1.0

# Liste des musiques et images
musique_liste = ["sons/Tokyo-Drift.mp3", "sons/Chill.wav", "sons/Legends-Never-Die.mp3"]
musique_images = ["texture/pixelcar.jpg", "texture/retro.gif", "texture/kaaris.jpg"]
# État initial
musique_courante = musique_liste[0]
image_courante = pygame.image.load(musique_images[0])

# Creation de la classe TextInput qui contient les attributs rect, color_inactive, color_active, 
# color, font, text, Pseudo, active, max_length et render_text ainsi que les méthodes render_text,
# handle_event, update et draw
class TextInput:
    """
    Classe TextInput qui contient les attributs rect, color_inactive, color_active,
    color, font, text, Pseudo, active, max_length et render_text ainsi que les méthodes render_text,
    handle_event, update et draw.
    """

# Constructeur de la classe TextInput qui permet de créer une instance de la classe TextInput
    def __init__(self, x, y, width, height, font=None, text='', pseudo="Entrez un Pseudo", max_length=20):
        """
        Constructeur de la classe TextInput qui permet de créer une instance de la classe TextInput.
        @x: int
        @y: int
        @width: int
        @height: int
        @font: police
        @text: string
        @pseudo: string
        @max_length: int
        """

        self.rect = pygame.Rect(x, y, width, height)
        self.color_inactive = GRIS
        self.color_active = GRIS_CLAIR
        self.color = self.color_inactive
        self.font = font or pygame.font.Font(None, 32)
        self.text = text
        self.Pseudo = pseudo
        self.active = False
        self.max_length = max_length
        self.render_text()
        
# Méthode pour render le texte
    def render_text(self):
        """
        Render le texte dans la zone de texte.
        """

        if self.text:
            self.txt_surface = self.font.render(self.text, True, NOIR)
        else:
            # Afficher le texte placeholder en gris si aucun texte n'est saisi
            self.txt_surface = self.font.render(self.Pseudo, True, (100, 100, 100))

# Méthode pour gérer les événements de la zone de texte  
    def handle_event(self, event):
        """
        Gère les événements de la zone de texte.
        @event: événement
        """

        if event.type == pygame.MOUSEBUTTONDOWN:
            # Active/désactive le champ si on clique dessus
            self.active = self.rect.collidepoint(event.pos)
            self.color = self.color_active if self.active else self.color_inactive
        
        if event.type == pygame.KEYDOWN:
            if self.active:
                if event.key == pygame.K_RETURN:
                    print(f"Texte saisi: {self.text}")
                    # Vous pouvez faire quelque chose avec le texte ici
                elif event.key == pygame.K_BACKSPACE:
                    self.text = self.text[:-1]
                else:
                    # Limite la longueur du texte
                    if len(self.text) < self.max_length and event.unicode.isprintable():
                        self.text += event.unicode
                self.render_text()

# Méthode pour mettre à jour la zone de texte     
    def update(self):
        """
        Met à jour la zone de texte.
        """

        # Garde le texte dans les limites du rectangle
        width = max(self.rect.width, self.txt_surface.get_width() + 10)
        self.rect.w = width

# Méthode pour dessiner la zone de texte     
    def draw(self, screen):
        """
        Dessine la zone de texte sur l'écran.
        @screen: écran
        """

        # Dessine le rectangle et le texte
        pygame.draw.rect(screen, self.color, self.rect, border_radius=5)
        pygame.draw.rect(screen, NOIR, self.rect, 2, border_radius=5)  # Bordure
        
        # Afficher le texte
        screen.blit(self.txt_surface, (self.rect.x + 5, self.rect.y + (self.rect.h - self.txt_surface.get_height()) // 2))

LARGEUR=1133
HAUTEUR=637
ecran = pygame.display.set_mode((LARGEUR, HAUTEUR))
pygame.display.set_caption("GP Kaizen")

background = pygame.image.load("texture/f1.jpg")  # Remplace par ton image
background = pygame.transform.scale(background, (LARGEUR, HAUTEUR))  # Ajuster à la fenêtre

# Couleurs
BLANC = (255, 255, 255)
NOIR = (0, 0, 0)
ROUGE = (200, 50, 50)
ROUGE_CLAIR = (255, 100, 100)
BLEU = (50, 100, 200)
BLEU_CLAIR = (100, 150, 255)
GRIS_CLAIR = (200, 200, 200)
GRIS = (126, 126, 126)

# Police
pygame.font.init()
police = pygame.font.Font(None, 40)  # Police par défaut, taille 40
police_tooltip=pygame.font.Font(None, 20)
police_30=pygame.font.Font(None, 30)


# Bouton 1
largeur_bouton1, hauteur_bouton1 = 200, 60
x_bouton1 = (LARGEUR/2 - largeur_bouton1-150) 
y_bouton1 = ((HAUTEUR/5)*4 - hauteur_bouton1)
rect_bouton1 = pygame.Rect(x_bouton1, y_bouton1, largeur_bouton1, hauteur_bouton1)

texte1 = police.render("Démarrer", True, NOIR)
rect_texte1 = texte1.get_rect(center=rect_bouton1.center)



# Bouton 2
largeur_bouton2, hauteur_bouton2 = 200, 60
x_bouton2 =  (LARGEUR/2 + largeur_bouton2 -50) 
y_bouton2 = ((HAUTEUR/5)*4 - hauteur_bouton2)
rect_bouton2 = pygame.Rect(x_bouton2, y_bouton2, largeur_bouton2, hauteur_bouton2)

texte2 = police.render("Charger", True, NOIR)
rect_texte2 = texte2.get_rect(center=rect_bouton2.center)


# Bouton 3
largeur_bouton3, hauteur_bouton3 = 200, 60
x_bouton3 =  (LARGEUR/2 + largeur_bouton3 -300) 
y_bouton3 = ((HAUTEUR/5)*4 - hauteur_bouton3)
rect_bouton3 = pygame.Rect(x_bouton3, y_bouton3, largeur_bouton3, hauteur_bouton3)

texte3 = police.render("Jouer", True, NOIR)
rect_texte3 = texte3.get_rect(center=rect_bouton3.center)


largeur_credits, hauteur_credits = 100, 30
x_credits = (LARGEUR - 100)
y_credits = (HAUTEUR - 35)
rect_credits = pygame.Rect(x_credits, y_credits, largeur_credits, hauteur_credits)

# Bouton Son
largeur_bouton_son, hauteur_bouton_son = 100, 30
x_bouton_son = LARGEUR - 110
y_bouton_son = 10
rect_bouton_son = pygame.Rect(x_bouton_son, y_bouton_son, largeur_bouton_son, hauteur_bouton_son)

#bouton changer musique
button_rect = pygame.Rect(10, 10, 250, 40)
# Menu déroulant
menu_visible = False
menu_rects = [pygame.Rect(50, 50 + i * 40, 150, 40) for i in range(len(musique_liste))]

# Methode pour afficher le bouton de musique
def afficher_bouton_musique():
    """
    Affiche le bouton de musique avec l'image et le nom de la musique courante.
    """

    surface_bouton = pygame.Surface((button_rect.width, button_rect.height), pygame.SRCALPHA)  # SRCALPHA permet d'utiliser la transparence
    pygame.draw.rect(surface_bouton, (169, 169, 169, 128), (0, 0, button_rect.width, button_rect.height), border_radius=20)
    ecran.blit(surface_bouton, button_rect.topleft)
    nom_musique = musique_courante.split('/')[-1][:-4]  # On enlève les 4 derniers caractères
    label = police.render(f"       {nom_musique}", True, BLANC)
    ecran.blit(label, (button_rect.x + 10, button_rect.y + 5))
    image_redimensionnee = pygame.transform.scale(image_courante, (30, 30))
    ecran.blit(image_redimensionnee, (button_rect.x +20 , button_rect.y + 5))

# Méthode pour afficher le menu déroulant
def afficher_menu_deroulant():
    """
    Affiche le menu déroulant avec les options de musique.
    """
    for i, rect in enumerate(menu_rects):
        surface_menu = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        pygame.draw.rect(surface_menu, (169, 169, 169, 128), (0, 0, rect.width, rect.height))
        ecran.blit(surface_menu, rect.topleft)
        label = police.render(f"Musique {i+1}", True, BLANC)
        ecran.blit(label, (rect.x + 10, rect.y + 5))

# Méthode pour changer la musique et l'image courantes
def changer_musique(nouvelle_musique, nouvelle_image):
    """
    Change la musique et l'image courantes.
    @nouvelle_musique: str
    @nouvelle_image: str
    """

    global musique_courante, image_courante
    musique_courante = nouvelle_musique
    image_courante = pygame.image.load(nouvelle_image)
    pygame.mixer.music.load(musique_courante)
    pygame.mixer.music.play(-1)  # Lecture en boucle

# Méthode pour afficher le label du son
def get_label_son():
    """
    Retourne le label du son en fonction de l'état de la musique.
    """

    return police_30.render("Son: On" if musique_active else "Son: Off", True, BLANC)

# Texte du bouton
texte_credits = police_30.render("Crédits", True, BLANC)
rect_textecredits = texte_credits.get_rect(center=rect_credits.center)

x_tooltip = x_credits - 50  # Centrage horizontal
y_tooltip = y_credits - 5  # Position de départ
# Texte du tooltip
tooltip_texte = police_tooltip.render("Irfat F., Georgio A., Clément J.", True, NOIR, GRIS)
rect_tooltip = tooltip_texte.get_rect(midbottom=(x_tooltip + largeur_credits // 2, y_tooltip - 10))

# Zone de texte pour saisir le nom du fichier
largeur_texte, hauteur_texte = 300, 50
x_texte = (LARGEUR // 2) - 150
y_texte =  (HAUTEUR // 5)*3
input_box = TextInput(x_texte, y_texte, largeur_texte, hauteur_texte, 
                     font=police, pseudo="Entrez un Pseudo", max_length=20)

# Fonction pour ouvrir un fichier
def ouvrir_fichier(file_queue):
    """
    Ouvre un dialogue de sélection de fichier et met le résultat dans une queue.
    """

    root = tk.Tk()
    root.withdraw()  # Cache la fenêtre principale Tkinter
    fichier = filedialog.askopenfilename(title="Sélectionner un fichier")
    file_queue.put(fichier)  # Stocke le fichier sélectionné dans la queue

# Fonction pour lancer un fichier Python
def lancer_fichier(test):
    """
    Lance un fichier Python dans un thread séparé.
    @test: string
    """

    def lancer_dialoguqe():
        try:
            # subprocess.run(["python", test])  # Remplace "test.py" par ton fichier
            subprocess.run([sys.executable, test])  # Utilise l'interpréteur Python actuelmmm
        except Exception as e:
            print(f"Erreur : {e}")
    threading.Thread(target=lancer_dialoguqe, daemon=True).start()  # Lancer un thread

# Fonction pour lancer une nouvelle simulation
def run_new():
    """
    Exécute une nouvelle simulation avec un fichier par défaut.
    """

    def lancer_run():
        test111 = maingenalg.MainGenAlg()
        test111.run_simulation(None)

    # Lancer PyBullet dans un thread
    thread = threading.Thread(target=lancer_run, daemon=True)
    thread.start()

    # Fermer immédiatement le menu après avoir lancé la simulation
    global continuer  # Utiliser la variable globale pour arrêter la boucle principale
    continuer = False  # Ferme la boucle principale immédiatement

    # Forcer Pygame à tourner plus souvent
    while thread.is_alive():
        pygame.event.pump()  # Permet à Pygame de rester réactif
        time.sleep(0.01)  # Évite que Pygame consomme trop de CPU

# Fonction pour charger une simulation existante
def run_load():
    """
    Exécute le chargement avec un fichier sélectionné par l'utilisateur.
    Attend que l'utilisateur choisisse un fichier avant de continuer.
    """

    file_queue = queue.Queue()  # Crée une queue pour stocker la sélection
    selection_thread = threading.Thread(target=ouvrir_fichier, args=(file_queue,))
    selection_thread.start()

    # Fermer immédiatement le menu après avoir lancé la simulation
    global continuer  # Utiliser la variable globale pour arrêter la boucle principale
    continuer = False  # Ferme la boucle principale immédiatement

    # Boucle d'attente pour éviter le blocage de Pygame
    while selection_thread.is_alive():
        pygame.event.pump()  # Permet à Pygame de rester réactif
        time.sleep(0.01)

    # Récupération du fichier sélectionné
    fichier_selectionne = file_queue.get()  

    if not fichier_selectionne:  # Si aucun fichier n'est sélectionné, on annule l'exécution
        print("Aucun fichier sélectionné. Annulation du chargement.")
        return

    def lancer_run():
        print("Lancement à partir du fichier : ",fichier_selectionne)
        test111 = maingenalg.MainGenAlg()
        test111.run_simulation(fichier_selectionne)

    # Lancer PyBullet dans un thread séparé
    thread = threading.Thread(target=lancer_run, daemon=True)
    thread.start()

    # Forcer Pygame à tourner plus souvent
    while thread.is_alive():
        pygame.event.pump()  
        time.sleep(0.01)  

# Fonction pour lancer le jeu
def run_lancer():   
    """
    Exécute le jeu avec un fichier de population par défaut.
    """
    
    fichier="population_jeu.pkl"
    pseudo = input_box.text if input_box.text else "Joueur"
    def lancer_run():
        jeu1 = jeu.Jeu()
        jeu1.run_simulation(fichier, pseudo)

    # Lancer PyBullet dans un thread
    thread = threading.Thread(target=lancer_run, daemon=True)
    thread.start()

    # Fermer immédiatement le menu après avoir lancé la simulation
    global continuer  # Utiliser la variable globale pour arrêter la boucle principale
    continuer = False  # Ferme la boucle principale immédiatement

    # Forcer Pygame à tourner plus souvent
    while thread.is_alive():
        pygame.event.pump()  # Permet à Pygame de rester réactif
        time.sleep(0.01)  # Évite que Pygame consomme trop de CPU

continuer = True
while continuer:
    ecran.blit(background, (0, 0))  # Afficher l'image en haut à gauche

    pos_souris = pygame.mouse.get_pos()

    # Changer la couleur si la souris est dessus
    if rect_bouton1.collidepoint(pos_souris):
        couleur_bouton1 = GRIS_CLAIR
    else:
        couleur_bouton1 = GRIS

    if rect_bouton2.collidepoint(pos_souris):
        couleur_bouton2 = GRIS_CLAIR
    else:
        couleur_bouton2 = GRIS

    if rect_credits.collidepoint(pos_souris):
        couleur_credits = NOIR
        afficher_tooltip = True
    else:
        couleur_credits = NOIR
        afficher_tooltip = False
    
    if rect_bouton3.collidepoint(pos_souris):
        couleur_bouton3 = GRIS_CLAIR
    else:
        couleur_bouton3 = GRIS


    # Dessiner les boutons
    pygame.draw.rect(ecran, couleur_bouton1, rect_bouton1, border_radius=10)
    ecran.blit(texte1, rect_texte1)    


    pygame.draw.rect(ecran, couleur_bouton2, rect_bouton2, border_radius=10)
    ecran.blit(texte2, rect_texte2)
    
    pygame.draw.rect(ecran, couleur_credits, rect_credits, border_radius=10)
    ecran.blit(texte_credits, rect_textecredits)

    pygame.draw.rect(ecran, couleur_bouton3, rect_bouton3, border_radius=10)
    ecran.blit(texte3, rect_texte3)

    pygame.draw.rect(ecran, NOIR, rect_bouton_son, border_radius=10)
    ecran.blit(get_label_son(), rect_bouton_son.move(10, 5))
    
    afficher_bouton_musique()
    if menu_visible:
        afficher_menu_deroulant()

    input_box.update()
    input_box.draw(ecran)

    if afficher_tooltip:
        ecran.blit(tooltip_texte, rect_tooltip)

    for evenement in pygame.event.get():
        if evenement.type==pygame.QUIT:
            continuer=False
        elif evenement.type==pygame.KEYDOWN:
            if evenement.key==pygame.K_ESCAPE:
                continuer=False
        elif evenement.type == pygame.MOUSEBUTTONDOWN:
            if rect_bouton1.collidepoint(evenement.pos):
                son_click.play()
                print("Lancement d'une nouvelle sauvegarde...")
                run_new()
            if rect_bouton2.collidepoint(evenement.pos):
                son_click.play()
                print("Chargement de la sauvegarde précédente...")
                run_load()
            if rect_bouton3.collidepoint(evenement.pos):            
                print("Lancement de la simulation...")
                son_click.play()
                run_lancer()
            if rect_bouton_son.collidepoint(evenement.pos):
                son_click.play()
                musique_active = not musique_active
                if musique_active:
                    pygame.mixer.music.play(-1)
                else:
                    pygame.mixer.music.stop()
            # Vérifier si le bouton de musique a été cliqué
            if button_rect.collidepoint(pos_souris):
                menu_visible = not menu_visible  # Afficher ou cacher le menu déroulant
            
            # Vérifier si un élément du menu déroulant a été cliqué
            if menu_visible:
                for i, rect in enumerate(menu_rects):
                    if rect.collidepoint(pos_souris):
                        changer_musique(musique_liste[i], musique_images[i])
                        menu_visible = False  # Fermer le menu après sélection

        
        input_box.handle_event(evenement)


        pygame.display.flip()  # Mise à jour correcte de l'affichage
pygame.mixer.music.stop()  # Arrêter la musique de fond
# Quitter Pygame après la boucle, pas avant
pygame.quit()
