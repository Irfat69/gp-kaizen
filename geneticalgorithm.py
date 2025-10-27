import pybullet as p
import random
import numpy as np


DOSSIER_POPULATION = "Population"

# Fonction qui renvoie la distance entre un point et une ligne
def distance_point_ligne(point, ligne_a, ligne_b):
    """
    Calcule la distance entre un point et une ligne définie par deux points.
    @point: liste de float
    @ligne_a: liste de float
    @ligne_b: liste de float
    @return: float
    """

    P = np.array(point)
    A = np.array(ligne_a)
    B = np.array(ligne_b)

    AB = B - A
    AP = P - A

    produit_vect = np.cross(AP, AB)

    distance = np.linalg.norm(produit_vect) / np.linalg.norm(AB)
    return distance

# Fonction qui renvoie le nombre de fois qu'une voiture a touché un mur
def nbr_touche_mur(liste):
    """
    Compte le nombre de fois qu'une voiture a touché un mur.
    @liste: liste de booléens
    @return: int
    """

    resultat = 0
    for elt in liste:
        if (elt):
            resultat += 1
    return resultat

# Fonction qui renvoie l'angle entre deux vecteurs
def calcul_position_angle(secteur, env):
    """
    Calcule la position et l'angle de la voiture dans le secteur donné.
    @secteur: int
    @env: Environnement
    @return: liste de float
    """

    vecteur_voiture =[(env.circuit.checkpoints_lignes[secteur][1][0] + env.circuit.checkpoints_lignes[secteur][0][0]) / 2,
                      (env.circuit.checkpoints_lignes[secteur][1][1] + env.circuit.checkpoints_lignes[secteur][0][1]) / 2,
                      0.5]
    vecteur_directeur_secteur = [env.circuit.checkpoints_lignes[secteur][1][0] - env.circuit.checkpoints_lignes[secteur][0][0],
                                 env.circuit.checkpoints_lignes[secteur][1][1] - env.circuit.checkpoints_lignes[secteur][0][1]]
    angle = np.arctan2(vecteur_directeur_secteur[0], -vecteur_directeur_secteur[1])
    vecteur_prochain_saut = [(env.circuit.checkpoints_lignes[(secteur + 1) % 42][1][0] + env.circuit.checkpoints_lignes[(secteur + 1) % 42][0][0]) / 2,
                             (env.circuit.checkpoints_lignes[(secteur + 1) % 42][1][1] + env.circuit.checkpoints_lignes[(secteur + 1) % 42][0][1]) / 2,
                             0.5]
    vec_voiture_to_prochain_x = vecteur_prochain_saut[0] - vecteur_voiture[0]
    vec_voiture_to_prochain_y = vecteur_prochain_saut[1] - vecteur_voiture[1]
    angle_to_prochain = np.arctan2(vec_voiture_to_prochain_y, vec_voiture_to_prochain_x)
    angle_diff = (angle - angle_to_prochain) % (2 * np.pi)

    if (abs(angle_diff - np.pi) < np.pi / 2):
        angle += np.pi

    return [vecteur_voiture, angle]

# Creation de la classe GeneticAlgorithm qui contient les attributs population_size, population, id_voitures, 
# mutation_rate et secteur_random et les méthodes initialize_population, evaluate_fitness,
# select_best, crossover, mutate, nbr_voiture_traversee, 
# avancer_secteur_random et generate_new_population
class GeneticAlgorithm:
    """
    Classe GeneticAlgorithm qui contient les attributs population_size, population, id_voitures,
    mutation_rate et secteur_random et les méthodes initialize_population, evaluate_fitness,
    select_best, crossover, mutate, nbr_voiture_traversee, avancer_secteur_random et generate_new_population.
    """
# Constructeur de la classe GeneticAlgorithm qui permet de créer une instance de la classe GeneticAlgorithm
    def __init__(self, population_size):
        """
        Constructeur de la classe GeneticAlgorithm qui permet de créer une instance de la classe GeneticAlgorithm.
        @population_size: int
        """

        self.population_size = population_size
        self.population = []
        self.id_voitures = []
        self.mutation_rate = 0.1
        self.secteur_random = 0

# Fonction qui initialise la population de voitures
    def initialize_population(self, env):
        """
        Initialise la population de voitures.
        @env: Environnement
        """

        for i in range(self.population_size):
            car_id = env.create_car([0,-90, 0.5], p.getQuaternionFromEuler([0, 0, 0]), "data/car2.urdf") 
            car_id.appliquer_adherence(1500)
            car_id.changer_couleur()
            self.id_voitures.append(car_id)
            gene_braquage = []
            gene_vitesse = []
            for i in range(len(env.circuit.checkpoints_lignes)):
                gene_braquage.append(np.random.uniform(-0.3, 0.3, size=1))
                gene_vitesse.append(np.random.uniform(2.5, 4, size=1))

            for j in range (-1, p.getNumJoints(car_id.car)):
                p.setCollisionFilterGroupMask(car_id.car, j, 1, 0)
            self.population.append({"car" : car_id, "genes" : [gene_vitesse, gene_braquage]})

# Fonction qui évalue la fitness de chaque voiture
    def evaluate_fitness(self, env):
        """
        Évalue la fitness de chaque voiture dans la population.
        @env: Environnement
        """

        for individual in self.population:
            fitness = [0. for _ in range(len(env.circuit.checkpoints_lignes))]
            pos = p.getBasePositionAndOrientation(individual["car"].car)[0]
            for j in range(individual["car"].secteur_actuel + 1):
                fitness_secteur = 0.
                if ((individual["car"].secteur_actuel > j) and 
                    (not (individual["car"].tabSecteur[j]))):
                    fitness_secteur += 20.
                    fitness_secteur -= individual["car"].tabOrientation[j] * 0.25
                    if (individual["car"].tabDistance[j] == float('inf')):
                        fitness_secteur -= 15.
                    else : 
                        fitness_secteur -= individual["car"].tabDistance[j] * 0.25
                    fitness[j] = fitness_secteur
                else:
                    if (individual["car"].secteur_actuel > j) : 
                        fitness_secteur += 2.
                        fitness_secteur -= individual["car"].tabOrientation[j] * 0.25
                        if (individual["car"].tabDistance[j] == float('inf')):
                            fitness_secteur -= 15.
                        else : 
                            fitness_secteur -= individual["car"].tabDistance[j] * 0.25
                    else :
                        next_index = (j + 1) % len(env.circuit.checkpoints_lignes)
                        distance_prochain_secteur = distance_point_ligne(pos, 
                                                             env.circuit.checkpoints_lignes[next_index][0],
                                                             env.circuit.checkpoints_lignes[next_index][1])
                        fitness_secteur -= distance_prochain_secteur.item() * 0.1
                    if (individual["car"].tabSecteur[j]) : 
                        fitness_secteur -= 2.
                    fitness_secteur += individual["genes"][0][j] * 2.
                    if (type(fitness_secteur) == float):
                        fitness[j] = fitness_secteur
                    else:
                        fitness[j] = fitness_secteur.item()
            individual["fitness"] = fitness
            individual["sum_fitness"] = np.sum(fitness)

# Fonction qui sélectionne les meilleurs individus de la population
    def select_best(self):
        """
        Sélectionne les meilleurs individus de la population.
        @return: liste de dictionnaires
        """

        best_population = sorted(self.population, key=lambda x: x["sum_fitness"], reverse=True)
        return best_population[:5]
    
# Fonction qui croise deux individus pour créer un nouvel individu
    def crossover(self, parent1, parent2, env):
        """
        Croise deux individus pour créer un nouvel individu.
        @parent1: dictionnaire
        @parent2: dictionnaire
        @env: Environnement
        @return: dictionnaire
        """

        child_gene_vitesse = []
        child_gene_braquage = []
        for _ in range(len(env.circuit.checkpoints_lignes)):
                child_gene_braquage.append(np.random.uniform(-0.3, 0.3, size=1))
                child_gene_vitesse.append(np.random.uniform(2.5, 4, size=1))
        for i in range(min(parent1["car"].secteur_actuel, parent2["car"].secteur_actuel) + 1):
            min_vitesse = min(parent1["genes"][0][i], parent2["genes"][0][i])
            max_vitesse = max(parent1["genes"][0][i], parent2["genes"][0][i])
            gene_vitesse = np.random.uniform(min_vitesse, max_vitesse, size=1)
            child_gene_vitesse[i] = gene_vitesse 
            child_gene_braquage[i] = np.random.uniform(min(parent1["genes"][1][i], parent2["genes"][1][i]),
                                                       max(parent1["genes"][1][i], parent2["genes"][1][i]),
                                                       size=1) 
        return [child_gene_vitesse, child_gene_braquage]

# Fonction qui mute les gènes d'un individu
    def mutate(self, genes):
        """
        Mutate les gènes d'un individu.
        @genes: liste de liste de float
        """

        if (random.random() < self.mutation_rate):
            mutation_vitesse = np.random.uniform(-0.2, 0.2, size=1)
            mutation_braquage = np.random.uniform(-0.05, 0.05, size=1)
            for i in range(len(genes[0])):
                if (i >= self.secteur_random):
                    genes[0][i] += mutation_vitesse * 2
                    genes[1][i] += mutation_braquage

# Fonction qui renvoie le nombre de voitures qui ont traversé chaque secteur
    def nbr_voiture_traversee(self, env):
        """
        Compte le nombre de voitures qui ont traversé chaque secteur.
        @env: Environnement
        @return: liste d'entiers
        """

        voiture_traverse_par_secteur = []
        for i in range(len(env.circuit.checkpoints_lignes)):
            voiture_traverse = 0
            for car in self.population:
                if (car["car"].secteur_actuel > i) :
                    voiture_traverse += 1
            voiture_traverse_par_secteur.append(voiture_traverse)
        return voiture_traverse_par_secteur

# Fonction qui avance le secteur random de la population
    def avancer_secteur_random(self, env):
        """
        Avance le secteur random de la population.
        @env: Environnement
        """

        voiture_traverse_par_secteur = self.nbr_voiture_traversee(env)
        i = 0
        while (voiture_traverse_par_secteur[i] > (self.population_size * 0.90)):
            self.secteur_random += 1
            i += 1

# Fonction qui génère une nouvelle population à partir de la population actuelle
    def generate_new_population(self, env):
        """
        Génère une nouvelle population à partir de la population actuelle.
        @env: Environnement
        """

        meilleurs_individus = self.select_best()
        nouveau_genes = []
        self.secteur_random = meilleurs_individus[0]["car"].secteur_actuel
        for elt in meilleurs_individus:
            nouveau_genes.append(elt["genes"])
        for _ in range(self.population_size // 10):
            gene_braquage = []
            gene_vitesse = []
            for i in range(meilleurs_individus[0]["car"].secteur_actuel):
                gene_vitesse.append(meilleurs_individus[0]["genes"][0][i])
                gene_braquage.append(meilleurs_individus[0]["genes"][1][i])
            for i in range(len(env.circuit.checkpoints_lignes) - meilleurs_individus[0]["car"].secteur_actuel):
                gene_braquage.append(np.random.uniform(-0.3, 0.3, size=1))
                gene_vitesse.append(np.random.uniform(2.5, 4, size=1))
            nouveau_genes.append([gene_vitesse, gene_braquage])
        for _ in range(self.population_size - (self.population_size // 10) - 5) : 
            parent1, parent2 = random.sample(meilleurs_individus, 2)
            child = self.crossover(parent1, parent2, env) 
            self.mutate(child)
            nouveau_genes.append(child)
        
        for j in range (self.population_size):
            self.population[j]["car"].resetPosition()
            self.population[j]["genes"] = nouveau_genes[j]
        self.secteur_random = 0
