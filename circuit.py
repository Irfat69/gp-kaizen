import pybullet as p
import math

from mur import Mur

# Creation de la classe Circuit qui contient les attributs murs, murs2 et checkpoints_lignes
# et la méthode create_circuit 
class Circuit:
    """
    Classe Circuit qui contient les ayttributs murs, les murs2 et checkpoints_lignes
    et la méthode create_circuit.
    """

# Constructeur de la classe Circuit qui permet de créer une instance de la classe Circuit
    def __init__(self):
        """
        Constructeur de la classe Circuit qui permet de créer une instance de la classe Circuit.
        """

        self.murs = []
        self.murs.append(Mur ((4.5, -100, 0), (0, 0, 0, 1), 84.5, 0.2, 2))
        self.murs.append(Mur ((0, -80, 0), (0, 0, 0, 1), 55, 0.2, 2))
        self.murs.append(Mur ((67, -70, 0), p.getQuaternionFromEuler([0, 0, math.radians(360 - 53.75)]), 37.2, 0.2, 2))
        self.murs.append(Mur ((40, -60, 0), p.getQuaternionFromEuler([0, 0, math.radians(360 - 53.13)]), 25, 0.2, 2))
        self.murs.append(Mur ((35, -20, 0), p.getQuaternionFromEuler([0, 0, math.radians(243.43)]), 22.36, 0.2, 2))
        self.murs.append(Mur ((50, -30, 0), p.getQuaternionFromEuler([0, 0, math.radians(242.82)]), 11.18, 0.2, 2))
        self.murs.append(Mur ((60, 0, 0), (0, 0, 0, 1), 15, 0.2, 2))
        self.murs.append(Mur ((75, -20, 0), (0, 0, 0, 1), 20, 0.2, 2))
        self.murs.append(Mur ((75, 40, 0), p.getQuaternionFromEuler([0, 0, math.radians(360 - 90)]), 40, 0.2, 2))
        self.murs.append(Mur ((95, 40, 0), p.getQuaternionFromEuler([0, 0, math.radians(360 - 90)]), 60, 0.2, 2))
        self.murs.append(Mur ((47.5, 80, 0), (0, 0, 0, 1), 27.5, 0.2, 2))
        self.murs.append(Mur ((47.5, 100, 0), (0, 0, 0, 1), 47.5, 0.2, 2))
        self.murs.append(Mur ((20, 65, 0), p.getQuaternionFromEuler([0, 0, math.radians(360 - 90)]), 15, 0.2, 2))
        self.murs.append(Mur ((0, 85, 0), p.getQuaternionFromEuler([0, 0, math.radians(360 - 90)]), 15, 0.2, 2))
        self.murs.append(Mur ((-2.5, 50, 0), (0, 0, 0, 1), 22.5, 0.2, 2))
        self.murs.append(Mur ((-22.5, 70, 0), (0, 0, 0, 1), 22.5, 0.2, 2))
        self.murs.append(Mur ((-40, 15, 0), p.getQuaternionFromEuler([0, 0, math.radians(360 - 113.2)]), 38.08, 0.2, 2))
        self.murs.append(Mur ((-62.5, 28.06, 0), p.getQuaternionFromEuler([0, 0, math.radians(360 - 112.65)]), 45.45, 0.2, 2))
        self.murs.append(Mur ((-55, -50, 0), p.getQuaternionFromEuler([0, 0, math.radians(360 - 90)]), 30, 0.2, 2))
        self.murs.append(Mur ((-80, -56.94, 0), p.getQuaternionFromEuler([0, 0, math.radians(360 - 90)]), 43.055, 0.2, 2))

        self.murs2 = []
        #4 murs de la pièce
        self.murs2.append(Mur ((200, -200, 0), (0, 0, 0, 1), 500, 0.2, 100))
        self.murs2.append(Mur ((200, 200, 0), (0, 0, 0, 1), 500, 0.2, 100))
        self.murs2.append(Mur ((-200, 200, 0), (0, 0, 1, 1), 500, 0.2, 100))
        self.murs2.append(Mur ((200, 200, 0), (0, 0, 1, 1), 500, 0.2, 100))

        #plafond + sol de la pièce
        self.murs2.append(Mur ((200, 200, 100), (0, 0, 1, 1), 500, 500, 0.2))
        self.murs2.append(Mur ((200, 200, -50), (0, 0, 1, 1), 500, 500, 0.2))




        haut_cp=-1  #checkpoints' height
        #ICI C (Y,X,Z), sur GeoGebra c'est (X,Y,Z)
        self.checkpoints_lignes = [  #42 checkpoint sur le circuit
        ((20,-100,haut_cp),(20,-80,haut_cp)),
        ((40,-100,haut_cp),(40,-80,haut_cp)),
        ((50,-100,haut_cp),(50,-80,haut_cp)),
        ((89,-100,haut_cp),(55,-80,haut_cp)),

        ((52.39,-76.52,haut_cp),(65,-67.27,haut_cp)),
        ((58.04,-57.78,haut_cp),(45.43,-67.24,haut_cp)),
        ((52.45,-50.15,haut_cp),(39.65,-59.54,haut_cp)),

        ((46.98,-42.7,haut_cp),(34.12,-52.16,haut_cp)),
        ((45,-40,haut_cp),(25,-40,haut_cp)),
        ((46.29,-37.42,haut_cp),(30.29,-29.42,haut_cp)),

        ((50.23,-29.37,haut_cp),(34.3,-21.41,haut_cp)),
        
        
        ((54.12,-21.77,haut_cp),(38.12,-13.77,haut_cp)),
        ((55,-20,haut_cp),(45,0,haut_cp)),
        ((58.51,-20,haut_cp),(58.51,0,haut_cp)),

        ((70,-20,haut_cp),(70,0,haut_cp)),
        ((95,-20,haut_cp),(75,0,haut_cp)),

        ((95,5,haut_cp),(75,5,haut_cp)),
        ((95,25,haut_cp),(75,25,haut_cp)),
        ((95,55,haut_cp),(75,55,haut_cp)),
        ((95,75,haut_cp),(75,75,haut_cp)),
        ((95,100,haut_cp),(75,80,haut_cp)),
        ((70,80,haut_cp),(70,100,haut_cp)),

        ((50,80,haut_cp),(50,100,haut_cp)),
        ((35,80,haut_cp),(35,100,haut_cp)),
        ((25,80,haut_cp),(25,100,haut_cp)),
        ((20,80,haut_cp),(0,100,haut_cp)),

        ((20,75,haut_cp),(0,75,haut_cp)),
        ((0,70,haut_cp),(20,50,haut_cp)),
        ((-5,50,haut_cp),(-5,70,haut_cp)),

        ((-20,70,haut_cp),(-20,50,haut_cp)),
        ((-25,50,haut_cp),(-45,70,haut_cp)),
        ((-55.15,45.68,haut_cp),(-31.24,35.44,haut_cp)),
        ((-63.8,24.93,haut_cp),(-40,15,haut_cp)),
        ((-70.74,8.31,haut_cp),(-47.19,-1.78,haut_cp)),

        ((-55,-20,haut_cp),(-80,-13.89,haut_cp)),

        ((-55,-35,haut_cp),(-80,-35,haut_cp)),
        ((-55,-55,haut_cp),(-80,-55,haut_cp)),
        ((-55,-75,haut_cp),(-80,-75,haut_cp)),
        ((-55,-80,haut_cp),(-80,-100,haut_cp)),
        ((-50,-100,haut_cp),(-50,-80,haut_cp)),
        ((-30,-100,haut_cp),(-30,-80,haut_cp)),
        ((-5,-100,haut_cp),(-5,-80,haut_cp)),
    ]


# fonction qui permet de créer le circuit sur pybullet
    def create_circuit(self) :
        """
        Fonction qui permet de créer le circuit sur pybullet.
        """
        
        ligne_arrivee = [(-30, -100, 0.1), (-30, -80, 0.1)]
        for mur in self.murs:
            collision_shape = p.createCollisionShape(p.GEOM_BOX, halfExtents=[mur.longueure, mur.largeur_bordure, mur.hauteur_bordure])
            mur.body_id=p.createMultiBody(baseCollisionShapeIndex=collision_shape, basePosition=mur.position, baseOrientation = mur.orientation)
        for mur in self.murs2:
            collision_shape = p.createCollisionShape(p.GEOM_BOX, halfExtents=[mur.longueure, mur.largeur_bordure, mur.hauteur_bordure])
            mur.body_id=p.createMultiBody(baseCollisionShapeIndex=collision_shape, basePosition=mur.position, baseOrientation = mur.orientation)

        for lignes in self.checkpoints_lignes:
            p.addUserDebugLine(lignes[0], lignes[1], lineColorRGB=[0, 0, 0], lineWidth=10)
        p.addUserDebugLine(ligne_arrivee[0], ligne_arrivee[1], lineColorRGB=[225, 225, 225], lineWidth=10)