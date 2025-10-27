import pybullet as p
import random
import numpy as np

# Fonction pour générer une couleur aléatoire en RGB
def generate_random_color():
    """
    Génère une couleur aléatoire au format RGBA.
    """

    return [random.random(), random.random(), random.random(), 1]  # RGBA

# Fonction pour calculer la distance entre deux points
def distance(p1, p2):
    """ 
    Calcule la distance entre deux points p1 et p2. 
    """

    return np.linalg.norm(np.array(p1) - np.array(p2))

# Creation de la classe Voiture qui contient les attributs car, basePos, baseOrientation, 
# secteur_actuel, tabSecteur, tabOrientation et tabDistance et les méthodes changer_couleur,
# changer_texture, appliquer_adherence, appliquer_vitesse, appliquer_braquage, set_controls,
# resetPosition, voiture_passe_entre.
class Voiture:
    """
    Classe Voiture qui contient les attributs car, basePos, baseOrientation,
    secteur_actuel, tabSecteur, tabOrientation et tabDistance et les méthodes changer_couleur,
    changer_texture, appliquer_adherence, appliquer_vitesse, appliquer_braquage, set_controls,
    resetPosition, voiture_passe_entre.
    """

# Constructeur de la classe Voiture qui permet de créer une instance de la classe Voiture
    def __init__(self, startPos, startOrientation, fichier):
        """
        Constructeur de la classe Voiture qui permet de créer une instance de la classe Voiture.
        @startPos: liste d'entier
        @startOrientation: liste d'entier
        @fichier: string
        """

        self.car = p.loadURDF(fichier, startPos, startOrientation)
        self.basePos = startPos
        self.baseOrientation = startOrientation
        self.secteur_actuel = 0
        self.tabSecteur = [False] * 42
        self.tabOrientation = [0] * 42
        self.tabDistance = [0] * 42

# Fonction pour changer la couleur de la voiture
    def changer_couleur(self):
        """
        Change la couleur de la voiture en une couleur aléatoire.
        """

        nouvelle_couleur = generate_random_color()
        p.changeVisualShape(self.car, -1, rgbaColor=nouvelle_couleur) 
    
# Fonction pour changer la texture de la voiture
    def changer_texture(self):
        """
        Change la texture de la voiture.
        """

        texture_id = p.loadTexture("texture/body3.jpg")
        texture_id2 = p.loadTexture("texture/carbonne.jpg")
        
        p.changeVisualShape(self.car, -1, textureUniqueId=texture_id) # -1 pour changer texture du chassis
        p.changeVisualShape(self.car, 0, textureUniqueId=texture_id) # 0 pour changer texture du chassis 2
        p.changeVisualShape(self.car, 7, textureUniqueId=texture_id2) # 5 pour Changer la texture de l'aileron avant
        p.changeVisualShape(self.car, 8, textureUniqueId=texture_id2) # 6 pour Changer la texture de l'aileron arriere

# Fonction pour appliquer l'adhérence aux roues de la voiture
    def appliquer_adherence(self, adherence):
        """
        Applique l'adhérence aux roues de la voiture.
        @adherence: float
        """

        p.changeDynamics(self.car, 2, lateralFriction=adherence)  # Roue avant gauche
        p.changeDynamics(self.car, 4, lateralFriction=adherence)  # Roue avant droite
        p.changeDynamics(self.car, 5, lateralFriction=adherence)  # Roue arrière gauche
        p.changeDynamics(self.car, 6, lateralFriction=adherence)  # Roue arrière droite

# Fonction pour appliquer la vitesse aux roues de la voiture
    def appliquer_vitesse(self, velocite, max_force):
        """
        Applique la vitesse aux roues de la voiture.
        @velocite: float
        @max_force: float
        """

        p.setJointMotorControl2(self.car, 2, p.VELOCITY_CONTROL, targetVelocity=velocite, force=max_force)
        p.setJointMotorControl2(self.car, 4, p.VELOCITY_CONTROL, targetVelocity=velocite, force=max_force)
        p.setJointMotorControl2(self.car, 5, p.VELOCITY_CONTROL, targetVelocity=velocite, force=max_force)
        p.setJointMotorControl2(self.car, 6, p.VELOCITY_CONTROL, targetVelocity=velocite, force=max_force)

# Fonction pour appliquer le braquage aux roues de la voiture
    def appliquer_braquage(self, angle):
        """
        Applique le braquage aux roues de la voiture.
        @angle: float
        """

        p.setJointMotorControl2(self.car, 1, p.POSITION_CONTROL, targetPosition=angle)  # Roue avant gauche
        p.setJointMotorControl2(self.car, 3, p.POSITION_CONTROL, targetPosition=angle)  # Roue avant droite

# Fonction pour appliquer la vitesse et le braquage aux roues de la voiture
    def set_controls(self, velocite, angle):
        """
        Applique la vitesse et le braquage aux roues de la voiture.
        @velocite: float
        @angle: float
        """

        self.vel = velocite
        self.angle = angle
        self.appliquer_vitesse(velocite, 300)
        self.appliquer_braquage(angle)

# Fonction pour réinitialiser la position de la voiture
    def resetPosition(self):
        """
        Réinitialise la position de la voiture.
        """

        p.resetBasePositionAndOrientation(self.car, self.basePos, self.baseOrientation)
        self.appliquer_vitesse(0, 300)
        self.appliquer_braquage(0)
        self.secteur_actuel = 0
        self.tabSecteur = [False] * 42
        self.tabOrientation = [0] * 42
        self.tabDistance = [0] * 42

# Fonction pour vérifier si la voiture passe entre deux points
    def voiture_passe_entre(self, p1, p2, position_voiture, tolérance=0.1):
        """ 
        Vérifie si la voiture passe entre les deux points p1 et p2. 
        tolérance = une zone autour du segment pour détecter le passage.
        @p1: tuple
        @p2: tuple
        @position_voiture: tuple
        @tolérance: float
        """

        assert type(p1) == tuple, "Pas un tuple"
        p1, p2, pos = np.array(p1[:2]), np.array(p2[:2]), np.array(position_voiture[:2])
    
        # Vecteur du segment et vecteur de p1 à la position de la voiture
        seg = p2 - p1
        seg_to_car = pos - p1
    
        # Projection scalaire de la voiture sur le segment
        proj_len = np.dot(seg_to_car, seg) / np.dot(seg, seg)
    
        # Vérifie si la projection est dans l'intervalle [0, 1]
        if 0 <= proj_len <= 1:
            # Calcule la position projetée sur le segment
            proj_point = p1 + proj_len * seg
            # Vérifie si la distance entre la position projetée et la position réelle de la voiture est inférieure à la tolérance
            return distance(proj_point, pos) <= tolérance
    
        return False