import pickle
import os
import math
import pybullet as p
import math
import customtkinter as ctk
from PIL import Image

from environnement import Environnement
from geneticalgorithm import GeneticAlgorithm
from voiture import Voiture

DOSSIER_POPULATION = "Population" # Dossier où les fichiers de population sont stockés

noms_possibles = [  # Liste de noms possibles pour les voitures
    "TurboX", "Viper", "Shadow", "DriftKing", "Rocket",
    "Phantom", "Nitro", "Storm", "Blaze", "Venom",
    "Flash", "Ghost", "Blizzard", "Thunder", "Inferno",
    "Comet", "Fury", "Wraith", "Jaguar", "Falcon",
    "Cobra", "Tornado", "Cyclone", "Titan", "Bolt"
]

# Creation de la classe Jeu qui contient les attributs velocite, angle, max_force, env, ga et voiture_principale
# et les méthodes passage_secteur, Tape_mur, load_population, mouvement, cree_gova, calculer_classement,
# afficher_classement, suivre_camera et run_simulation
class Jeu:
    """
    Classe Jeu qui contient les attributs velocite, angle, max_force, env, ga et voiture_principale
    ainsi que les méthodes passage_secteur, Tape_mur, load_population, mouvement, cree_gova,
    calculer_classement, afficher_classement, suivre_camera et run_simulation.
    """

# Constructeur de la classe Jeu qui permet de créer une instance de la classe Jeu
    def __init__(self, population_size=25):
        """
        Constructeur de la classe Jeu qui permet de créer une instance de la classe Jeu.
        @population_size: int
        """

        self.velocite = 300
        self.angle = 0
        self.max_force = 300
        self.env = Environnement() # Création de l'environnement du jeu
        self.ga = GeneticAlgorithm(population_size) # Création de l'algorithme génétique
        self.ga.initialize_population(self.env) # Initialisation de la population de l'algorithme génétique
        self.voiture_principale = None # Variable pour stocker la voiture principale

    # Fonction qui vérifie si une voiture a passé un secteur et met à jour son secteur actuel
    def passage_secteur(self, car):
        """
        Fonction qui permet de savoir quand la voiture passe entre deux checkpoints.
        @car: Voiture
        """

        position_voiture = p.getBasePositionAndOrientation(car.car)[0]
        secteur_actuel = car.secteur_actuel
        if(car.voiture_passe_entre(self.env.circuit.checkpoints_lignes[car.secteur_actuel][0], 
                                self.env.circuit.checkpoints_lignes[car.secteur_actuel][1],
                                position_voiture)):
            secteur_actuel = (car.secteur_actuel + 1) % len(self.env.circuit.checkpoints_lignes)
        return secteur_actuel

# Fonction qui permet de savoir si la voiture tape un mur
    def Tape_mur(self,voiture,circuit):
        """
        Fonction qui permet de savoir si la voiture tape un mur.
        @voiture: Voiture
        @circuit: Circuit
        """

        for mur in self.env.circuit.murs:
            if len(p.getContactPoints(voiture.car, mur.body_id)) > 0:
                voiture.tabSecteur[voiture.secteur_actuel]=True

# Fonction qui permet de charger la population depuis un fichier
    def load_population(self, filename):
        """
        Charge la population depuis un fichier pickle.
        @filename: string
        @return: list de dictionnaire ou None
        """

        filepath = os.path.join(DOSSIER_POPULATION, filename)  # Chargement depuis "Population/"
        if os.path.exists(filepath):
            with open(filepath, "rb") as f:
                return pickle.load(f)
        return None

# Fonction qui permet de modifier le mouvement de la voiture
    def mouvement(self, direction):
        """
        Modifie la vitesse et l'angle de la voiture en fonction de la direction donnée.
        @direction: string
        """

        if direction == "gauche":
            self.angle = -0.3
        elif direction == "droite":
            self.angle = 0.3
        elif direction == "accélérer":
            self.velocite = min(self.velocite + 2, 300)
            self.angle = 0
        elif direction == "freiner":
            self.velocite = max(self.velocite - 3, -100)
            self.angle = 0
        else:  
            if self.velocite < 0:
                self.velocite += 1
            elif self.velocite > 0:
                self.velocite -= 1
            self.angle = 0

# Fonction qui permet de créer une voiture dans l'environnement
    def cree_gova(self):
        """
        Fonction qui permet de créer une voiture dans l'environnement.
        @return: Voiture
        """

        adherence = 1500
        car = Voiture([0,-90, 0.5], p.getQuaternionFromEuler([0, 0, 0]), "data/car2.urdf")
        vehicles = []
        vehicles.append(car)
        for k in range(-1, p.getNumJoints(car.car)):
            p.setCollisionFilterGroupMask(car.car, k, 1, 0)
        car.appliquer_adherence(adherence)
        car.changer_texture()
        return car

# Fonction qui permet de calculer le classement des voitures
    def calculer_classement(self, pseudo):
        """
        Calcule le classement des voitures en fonction de leur secteur actuel.
        @pseudo: string
        @return: list de tuple (nom, secteur)
        """

        classement = []

        # Ajouter la voiture principale (joueur)
        secteur_principal = self.voiture_principale.secteur_actuel
        classement.append((pseudo, secteur_principal))
        
        # Ajouter les voitures de la population
        for i, individual in enumerate(self.ga.population):
            voiture = individual["car"]
            secteur_actuel = voiture.secteur_actuel

            nom_voiture = noms_possibles[i % len(noms_possibles)]
            classement.append((nom_voiture, secteur_actuel))
        
        classement.sort(key=lambda x: -x[1])

        print("\n🏁 Classement actuel 🏁:")
        for rank, (nom, _) in enumerate(classement, start=1):
            print(f"{rank}. {nom}")

        return classement

# Fonction qui permet d'afficher le classement final dans une fenêtre tkinter
    def afficher_classement(self, classement, pseudo):    
        """
        Affiche le classement final dans une fenêtre tkinter.
        @classement: list de tuple (nom, secteur)
        @pseudo: string
        """

        root = ctk.CTk()
        root.title("Classement Final")
        ctk.set_appearance_mode("dark")

        img2 = Image.open("texture/trophy.jpg")
        label_title = ctk.CTkLabel(root, text="  CLASSEMENT FINAL  ", font=("Arial", 22, "bold"), text_color="black",
                                   fg_color="white", corner_radius=32,image=ctk.CTkImage(img2), compound="left" )
        label_title.pack(pady=20)

        frame = ctk.CTkScrollableFrame(master=root, fg_color="grey",border_color="grey",border_width=2,orientation="vertical",
                                       scrollbar_button_color="black", corner_radius=32)
        frame.pack(pady=20, padx=20, fill="both", expand=True)

        for rank, (nom, secteur) in enumerate(classement, start=1):
            ctk.CTkLabel(frame, text=f"{rank}. {nom}", font=("Arial", 22)).pack()

        if pseudo and classement and classement[0][0] != pseudo:
            image_path = "texture/tristo.gif"  # Un GIF spécial si le joueur n'est pas 1er
        else:
            image_path = "texture/giphy.gif"  # Le GIF classique pour le 1er
        
        try:
            pil_image = Image.open(image_path)
        except Exception as e:
            print(f"❌ Erreur : Impossible de charger l'image {image_path}\n{e}")
            return
        
        frames = []
        try:
            while True:
                img_frame = pil_image.copy()
                frame = ctk.CTkImage(light_image=img_frame, size=img_frame.size)
                frames.append(frame)
                pil_image.seek(len(frames))
        except EOFError:
            pass 

        label_image = ctk.CTkLabel(root, text="", image=None)
        label_image.pack(pady=20)

        def update_gif(ind=0):
            frame = frames[ind]
            label_image.configure(image=frame)
            root.after(100, update_gif, (ind + 1) % len(frames))  # Change l'image toutes les 100ms

        update_gif()  # Lancer l'animation
        img = Image.open("texture/1828774.png")
        button_close = ctk.CTkButton(root, text="Fermer", corner_radius=32, fg_color="#7F8C8D", hover_color="#BDC3C7",border_color="#2C3E50",border_width=2,image=ctk.CTkImage(img), command=root.destroy)
        button_close.pack(pady=20)

        root.mainloop()

# Fonction qui permet de suivre la voiture avec la caméra
    def suivre_camera(self, car):
        """
        Suivre la voiture avec la caméra.
        @car: Voiture
        """

        position_car, orientation_car = p.getBasePositionAndOrientation(car.car)
        camera_target = position_car
        camera_pitch = 1056
        camera_distance = 15
        
        euler_angles = p.getEulerFromQuaternion(orientation_car)
        yaw = (euler_angles[2] *180 / math.pi) -90
        p.resetDebugVisualizerCamera(
            cameraDistance=camera_distance,
            cameraYaw=yaw,
            cameraPitch=camera_pitch,
            cameraTargetPosition=camera_target
        )
        
# Fonction qui permet de faire tourner le jeu 
    def run_simulation(self, fichier_a_charger, pseudo):
        """
        Fonction principale qui exécute la simulation.
        @fichier_a_charger: string
        @pseudo: string
        """

        temp_population = self.load_population(fichier_a_charger)
        if temp_population is not None:
            self.ga.population = temp_population
            print("✅ Population chargée depuis la sauvegarde.")
        else:
            print(f"❌ Échec du chargement de {fichier_a_charger}.")
        self.env.change_text()
        self.voiture_principale = self.cree_gova()
        self.mouvement("neutre")
        while True:
            self.voiture_principale.appliquer_vitesse(self.velocite, self.max_force)
            self.voiture_principale.appliquer_braquage(self.angle)
            
            keys = p.getKeyboardEvents()
            if ord('q') in keys:  # Touche 'q' pour tourner à gauche
                self.mouvement("gauche")
            elif ord('d') in keys:  # Touche 'd' pour tourner à droite
                self.mouvement("droite")
            elif ord('z') in keys:  # Touche 'd' pour tourner à droite
                self.mouvement("accélérer")
            elif ord('s') in keys:  # Touche 'd' pour tourner à droite
                self.mouvement("freiner")
            else:  
                self.mouvement("neutre")

            self.suivre_camera(self.voiture_principale)

            self.voiture_principale.secteur_actuel = self.passage_secteur(self.voiture_principale)
            for individual in self.ga.population:
                individual["car"].secteur_actuel = self.passage_secteur(individual["car"])
                individual["car"].appliquer_vitesse(individual["genes"][0][individual["car"].secteur_actuel] * 10, 300)
                individual["car"].appliquer_braquage(individual["genes"][1][individual["car"].secteur_actuel])
            p.stepSimulation()

            self.calculer_classement(pseudo)

            for individual in self.ga.population:
                if individual["car"].secteur_actuel == len(self.env.circuit.checkpoints_lignes) - 1:
                    print("\n🏁 COURSE TERMINÉE PAR UNE IA ! CLASSEMENT FINAL 🏁")
                    classement_final = self.calculer_classement(pseudo)
                    self.afficher_classement(classement_final, pseudo)
                    return

            if self.voiture_principale.secteur_actuel == len(self.env.circuit.checkpoints_lignes) - 1:
                print("\n🏁 COURSE TERMINÉE PAR LE JOUEUR ! CLASSEMENT FINAL 🏁")
                classement_final = self.calculer_classement(pseudo)
                self.afficher_classement(classement_final, pseudo)
                return
            

if __name__ == "__main__":
    jeu = Jeu()
    jeu.run_simulation()