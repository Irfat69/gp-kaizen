import pybullet as p
import pybullet_data

from circuit import Circuit
from voiture import Voiture

# Creation de la classe Environnement qui contient les attributs client, plane, circuit 
# et les méthodes load_environment, create_car, reset et change_text
class Environnement:
    """
    Classe Environnement qui contient les attributs client, plane, circuit
    et les méthodes load_environment, create_car, reset et change_text.
    """

    # Constructeur de la classe Environnement qui permet de créer une instance de la classe Environnement
    def __init__(self):
        """
        Constructeur de la classe Environnement qui permet de créer une instance de la classe Environnement.
        """

        self.client = p.connect(p.GUI)
        p.setAdditionalSearchPath(pybullet_data.getDataPath())
        p.setGravity(0, 0, -9.8)
        self.plane = p.loadURDF("plane.urdf")
        self.circuit = Circuit()
        self.circuit.create_circuit()
        camera_target = [0, 0, 1]  # Point que la caméra regarde
        camera_position = [0, 0, 300]  # Position initiale de la caméra
        camera_yaw = 270  # Angle horizontal (rotation autour de l'axe vertical)
        camera_pitch = 1000  # Angle vertical (inclinaison)
        camera_distance = 100  # Distance entre la caméra et le point cible
        p.resetDebugVisualizerCamera(
            cameraDistance=camera_distance,
            cameraYaw=camera_yaw,
            cameraPitch=camera_pitch,
            cameraTargetPosition=[0,0,0]
        )
        p.changeDynamics(self.plane, -1, lateralFriction=50000)  # Adherence au sol

# Fonction qui permet de charger l'environnement
    def load_environment(self):
        """
        Fonction qui permet de charger l'environnement.
        """
        self.plane = p.loadURDF("plane.urdf")
        self.circuit = Circuit()
        self.circuit.create_circuit()

# Fonction qui permet de créer une voiture dans l'environnement
    def create_car(self, startPos, startOrientation, nomFichier):
        """
        Fonction qui permet de créer une voiture dans l'environnement.
        @startPos: liste d'entier 
        @startOrientation: liste d'entier
        @nomFichier: Chaine de caractère
        """
        car = Voiture(startPos, startOrientation, nomFichier)
        return car
    
# Fonction qui permet de réinitialiser l'environnement
    def reset(self):
        """
        Fonction qui permet de réinitialiser l'environnement.
        """
        p.resetSimulation()
        self.load_environment()
   
# Fonction qui permet de changer la texture des murs et du sol
    def change_text(self):
        """
        Fonction qui permet de changer la texture des murs et du sol.
        """
        texture_murs2 = p.loadTexture("texture/ciel.png")
        texture_id2 = p.loadTexture("texture/black.jpg")        
        p.changeVisualShape(self.plane, -1, textureUniqueId=texture_id2)

        for mur in self.circuit.murs:
            p.changeVisualShape(mur.body_id, -1,rgbaColor=[1, 1, 1, 1])
        for mur in self.circuit.murs2:
            p.changeVisualShape(mur.body_id, -1, textureUniqueId=texture_murs2,rgbaColor=[1, 1, 1, 1])
            
    
   