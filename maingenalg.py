import time
import pickle
import os
import pybullet as p
import numpy as np
import math
import glob
import re

from environnement import Environnement
from geneticalgorithm import GeneticAlgorithm

DOSSIER_COMPTEUR = "Generation_counter"
DOSSIER_POPULATION = "Population"

# Creation de la classe MainGenAlg qui contient les attributs env, ga, num_generations, save_interval,
# generation_counter_filename, start_index et global_generation et les méthodes passage_secteur, Tape_mur,
# angle_entre_vecteurs, angle_voiture_secteur, envoie_rayon, get_distance_murs, simulation_generation,
# save_population, load_population, load_generation_counter, save_generation_counter et run_simulation
class MainGenAlg:
    """
    Classe MainGenAlg qui contient les attributs env, ga, num_generations, save_interval,
    generation_counter_filename, start_index et global_generation et les méthodes passage_secteur, Tape_mur,
    angle_entre_vecteurs, angle_voiture_secteur, envoie_rayon, get_distance_murs, simulation_generation,
    save_population, load_population, load_generation_counter, save_generation_counter et run_simulation.
    """

# Constructeur de la classe MainGenAlg qui permet de créer une instance de la classe MainGenAlg
    def __init__(self, population_size=25, num_generations=50, save_interval=10):
        """
        Constructeur de la classe MainGenAlg qui permet de créer une instance de la classe MainGenAlg.
        @population_size: int 
         @num_generations: int
        @save_interval: int
        """

        self.env = Environnement()
        self.ga = GeneticAlgorithm(population_size)
        self.num_generations = num_generations
        self.save_interval = save_interval
        self.generation_counter_filename = os.path.join(DOSSIER_COMPTEUR, "generation_counter.txt")
        self.start_index = self.get_next_population_index()
        self.ga.initialize_population(self.env)
        self.global_generation = self.load_generation_counter()
        print(f"Démarrage à partir de la génération {self.global_generation + 1}")

# Fonction qui permet de vérifier si la voiture est passée dans le secteur
    def passage_secteur(self, car):
        """
        Vérifie si la voiture est passée dans le secteur actuel.
        @car: Voiture
        """

        position_voiture, orientation_voiture = p.getBasePositionAndOrientation(car.car)
        secteur_actuel = car.secteur_actuel
        if(car.voiture_passe_entre(self.env.circuit.checkpoints_lignes[car.secteur_actuel][0], 
                                self.env.circuit.checkpoints_lignes[car.secteur_actuel][1],
                                position_voiture)):
            self.angle_voiture_secteur(orientation_voiture, car)
            self.get_distance_murs(car, self.ga.id_voitures)
            secteur_actuel = (car.secteur_actuel + 1) % len(self.env.circuit.checkpoints_lignes)
        return secteur_actuel

# Fonction qui permet de vérifier si la voiture a tapé un mur
    def Tape_mur(self,voiture,circuit):
        """
        Vérifie si la voiture a tapé un mur.
        @voiture: Voiture
        @circuit: Circuit
        """

        for mur in self.env.circuit.murs:
            if len(p.getContactPoints(voiture.car, mur.body_id)) > 0:
                voiture.tabSecteur[voiture.secteur_actuel]=True

# Fonction qui permet de calculer l'angle entre deux vecteurs
    def angle_entre_vecteurs(self, v1, v2):
        """
        Calcule l'angle entre deux vecteurs en degrés.
        @v1: numpy array
        @v2: numpy array
        """

        produit_scalaire = np.dot(v1, v2)
        norme_v1 = np.linalg.norm(v1)
        norme_v2 = np.linalg.norm(v2)
        cos_theta = produit_scalaire / (norme_v1 * norme_v2)
        cos_theta = np.clip(cos_theta, -1., 1.)
        return math.degrees(np.arccos(cos_theta))
    
# Fonction qui permet de calculer l'angle entre la voiture et le secteur
    def angle_voiture_secteur(self, orientation_voiture, car):
        """
        Calcule l'angle entre la voiture et le secteur actuel.
        @orientation_voiture: numpy array
        @car: Voiture
        """

        vecteur_ligne = np.array([self.env.circuit.checkpoints_lignes[car.secteur_actuel][1][0] - 
                                self.env.circuit.checkpoints_lignes[car.secteur_actuel][0][0],
                                self.env.circuit.checkpoints_lignes[car.secteur_actuel][1][1] - 
                                self.env.circuit.checkpoints_lignes[car.secteur_actuel][0][1],
                                0])
        
        matrice_rotation = p.getMatrixFromQuaternion(orientation_voiture)
        vecteur_voiture = np.array([matrice_rotation[0], matrice_rotation[3], matrice_rotation[6]])

        angle = self.angle_entre_vecteurs(vecteur_voiture, vecteur_ligne)
        car.tabOrientation[car.secteur_actuel] = abs(angle - 90)
        #print(f"Angle : {angle}")

# Fonction qui permet d'envoyer un rayon de la voiture vers le mur
    def envoie_rayon(self, pos_depart, vect_directeur, long_rayon, voitures):
        """
        Envoie un rayon depuis la position de départ dans la direction du vecteur directeur.
        @pos_depart: numpy array
        @vect_directeur: numpy array
        @long_rayon: float
        @voitures: list de voitures
        """

        max_rebonds = 100
        pos_courrente = pos_depart

        for _ in range(max_rebonds):
            pos_fin = pos_courrente + vect_directeur * long_rayon
            touche = p.rayTest(pos_courrente.tolist(), pos_fin.tolist())[0]

            touche_id, pos_touche = touche[0], touche[3]

            if (touche_id == -1):
                return float('inf')
            
            if (touche_id not in voitures):
                return np.linalg.norm(np.array(pos_touche) - pos_depart)
            
            pos_courrente = np.array(pos_touche)
        return float('inf')

# Fonction qui permet de calculer la distance entre la voiture et le mur
    def get_distance_murs (self, car, voitures):
        """
        Calcule la distance entre la voiture et le mur.
        @car: Voiture
        @voitures: list de voitures
        """

        position, orientation = p.getBasePositionAndOrientation(car.car)
        matrice_rotation = p.getMatrixFromQuaternion(orientation)
        vecteur_droite = np.array([matrice_rotation[1], matrice_rotation[4], matrice_rotation[7]])

        long_rayon = 500

        distance_droite = self.envoie_rayon(np.array(position), vecteur_droite, long_rayon, voitures)
        distance_gauche = self.envoie_rayon(np.array(position), -vecteur_droite, long_rayon, voitures)

        distance_resultat = abs(distance_droite - distance_gauche)
        car.tabDistance[car.secteur_actuel] = distance_resultat

# Fonction qui permet de simuler la génération de la voiture
    def simulation_generation(self,individu):
        """
        Simule la génération de la voiture.
        @individu: dictionnaire
        """

        car = individu["car"]
        genes = individu["genes"]
        car.set_controls(genes[0] * 10, genes[1])
        for i in range(200):
            car.secteur_actuel = self.passage_secteur(car)
            car.appliquer_vitesse(genes[0] * 10, 300)
            car.appliquer_braquage(genes[1])
            p.stepSimulation()
            time.sleep(1/240)

# Fonction qui permet de récupérer l'index de la prochaine population
    def get_next_population_index(self):
        """
        Récupère l'index de la prochaine population à partir des fichiers existants.
        @return: int
        """

        i = 0
        while glob.glob(os.path.join(DOSSIER_POPULATION, f"population_{i}_*.pkl")):
            i += 1
        print(i)
        return i

# Fonction qui permet de sauvegarder la population
    def save_population(self, population, filename=None):
        """
        Sauvegarde la population dans un fichier pickle.
        @population: list de dictionnaires
        @filename: str
        """

        if filename==None: #quand on appuie sur démarrer
            filename = f"population_{self.start_index}_{self.global_generation}.pkl"
        else:
            basename = os.path.basename(filename)
            match = re.match(r"population_(\d+)_(\d+)\.pkl", basename)
            if match:
                index = int(match.group(1))  # Premier nombre capturé
                filename = f"population_{index}_{self.global_generation}.pkl"
            else:
                print("Format de fichier invalide.")
                print(filename)

        filepath = os.path.join(DOSSIER_POPULATION, filename)

        # Vérifier et créer le dossier s'il n'existe pas
        os.makedirs(os.path.dirname(filepath), exist_ok=True)

        with open(filepath, "wb") as f:
            pickle.dump(population, f)
        print(f"✅ Population sauvegardée sous : {filepath}")

# Fonction qui permet de charger la population
    def load_population(self, filename):
        """
        Charge la population à partir d'un fichier pickle.
        @filename: string
        @return: list de dictionnaires
        """

        filepath = os.path.join(DOSSIER_POPULATION, filename)  # Chargement depuis "Population/"
        if os.path.exists(filepath):
            with open(filepath, "rb") as f:
                return pickle.load(f)
        return None
    
# Fonction qui permet de charger le compteur de génération
    def load_generation_counter(self, filename="generation_counter.txt"):
        """
        Charge le compteur de génération à partir d'un fichier texte.
        @filename: string
        @return: int
        """

        filepath = os.path.join(DOSSIER_COMPTEUR, filename)
        if not os.path.exists(DOSSIER_COMPTEUR):  # Vérifie si le dossier existe
            os.makedirs(DOSSIER_COMPTEUR)
            return 0  # Retourne 0 si le dossier et le fichier n'existent pas encore

        if os.path.exists(filepath):
            with open(filepath, "r") as f:
                content = f.read().strip()
                if content.isdigit():
                    return int(content)
        return 0

# Fonctions pour sauvegarder le compteur de génération
    def save_generation_counter(self,counter, filename="generation_counter.txt"):
        """
        Sauvegarde le compteur de génération dans un fichier texte.
        @counter: int
        @filename: string
        """

        with open(filename, "w") as f:
            f.write(str(counter))

# Fonction principale qui permet de lancer la simulation
    def run_simulation(self, fichier_a_charger=None):
        """
        Fonction principale qui permet de lancer la simulation.
        @fichier_a_charger: string
        """

        self.env.change_text()
        if fichier_a_charger:
            print("✅ Population chargée depuis la sauvegarde.")
            self.ga.population = self.load_population(fichier_a_charger)
        else:
            print("⚠️ Aucune sauvegarde trouvée, démarrage avec une nouvelle population.")
        
        while True:
            self.global_generation += 1
            print(f"--- Génération {self.global_generation} ---")
            for i in range(2000 * ((self.global_generation // 5) + 1)):      #Changer j par self.global_generation pour avoir le temps de calcul correspondant
                for individual in self.ga.population:
                    individual["car"].secteur_actuel = self.passage_secteur(individual["car"])
                    individual["car"].appliquer_vitesse(individual["genes"][0][individual["car"].secteur_actuel] * 10, 300)
                    individual["car"].appliquer_braquage(individual["genes"][1][individual["car"].secteur_actuel])
                    self.Tape_mur(individual["car"],self.env.circuit)
                p.stepSimulation()
            self.ga.evaluate_fitness(self.env)
            self.ga.generate_new_population(self.env)

            # Sauvegarder l'historique (et la population) toutes les 10 générations
            if fichier_a_charger:
                if (self.global_generation ) % self.save_interval == 0:
                    self.save_population(self.ga.population, fichier_a_charger)
            else:
                if (self.global_generation ) % self.save_interval == 0:
                    self.save_population(self.ga.population)
            self.save_generation_counter(self.global_generation, self.generation_counter_filename)

if __name__ == "__main__":
    main_gen_alg = MainGenAlg()
    main_gen_alg.run_simulation()