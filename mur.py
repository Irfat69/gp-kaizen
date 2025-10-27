# Creation de la classe Mur qui contient les attributs position, orientation, longueure, largeur, hauteur et body_id
class Mur:   
    """
    Classe Mur qui contient les attributs position, orientation, longueure, largeur, hauteur et body_id.
    """

# Constructeur de la classe Mur qui permet de créer une instance de la classe Mur
    def __init__(self, position, orientation, longueure, largeur, hauteur):
        """
        Constructeur de la classe Mur qui permet de créer une instance de la classe Mur.
        @position: liste d'int
        @orientation: liste d'int
        @longueure: liste d'int
        @largeur: liste d'int
        @hauteur: liste d'int
        """
        
        self.position = position
        self.orientation = orientation
        self.longueure = longueure
        self.largeur_bordure = largeur
        self.hauteur_bordure = hauteur
        self.body_id=0

