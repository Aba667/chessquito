# Fichier : pieces.py

def est_case_valide(ligne, colonne):
    """Vérifie si une coordonnée (ligne, colonne) est bien sur le plateau 4x4."""
    return 0 <= ligne < 4 and 0 <= colonne < 4

def est_chemin_libre(plateau_actuel, pos_depart, pos_arrivee):
    """
    Vérifie si le chemin entre pos_depart et pos_arrivee est libre de toute pièce.
    Ne s'applique qu'aux pièces qui ne "sautent" pas (Tour, Fou, Reine, Reine-Roi).
    Les pions sont traités à part car leur capture est diagonale et leur mouvement vertical.
    
    Args:
        plateau_actuel (list): L'état actuel du plateau.
        pos_depart (tuple): Coordonnées de départ (ligne, colonne).
        pos_arrivee (tuple): Coordonnées d'arrivée (ligne, colonne).
    Returns:
        bool: True si le chemin est libre, False sinon.
    """
    dr = pos_arrivee[0] - pos_depart[0]
    dc = pos_arrivee[1] - pos_depart[1]

    # Déterminer la direction du pas
    step_r = 0
    if dr > 0: step_r = 1
    elif dr < 0: step_r = -1

    step_c = 0
    if dc > 0: step_c = 1
    elif dc < 0: step_c = -1
    
    # Si c'est un mouvement de cavalier, il n'y a pas de chemin à vérifier
    # (le cavalier saute par-dessus les pièces). Cette fonction ne devrait pas être appelée pour un cavalier.
    # Pour les pions, le chemin n'est vérifié que pour le double pas initial.
    
    r, c = pos_depart[0] + step_r, pos_depart[1] + step_c
    while (r, c) != pos_arrivee:
        if plateau_actuel[r][c] is not None:
            return False # Il y a une pièce sur le chemin
        r += step_r
        c += step_c
    
    return True # Le chemin est libre


# --- Fonctions pour obtenir les mouvements BRUTS (déplacements relatifs) pour chaque type de pièce ---
# Ces fonctions ne tiennent pas compte des pièces sur le plateau, ni des limites du plateau.
# Elles renvoient juste les DÉPLACEMENTS POSSIBLES (dr, dc).

def get_mouvements_bruts_reine():
    """Retourne les déplacements bruts (dr, dc) pour une Reine."""
    mouvements = []
    directions = [
        (-1, 0), (1, 0), (0, -1), (0, 1),  # Horizontal et Vertical
        (-1, -1), (-1, 1), (1, -1), (1, 1)  # Diagonales
    ]
    for dl, dc in directions:
        for i in range(1, 4): # Sur un 4x4, max distance de 3 cases
            mouvements.append((dl * i, dc * i))
    return mouvements, mouvements

def get_mouvements_bruts_tour():
    """Retourne les déplacements bruts (dr, dc) pour une Tour."""
    mouvements = []
    directions = [
        (-1, 0), (1, 0), (0, -1), (0, 1)  # Horizontal et Vertical
    ]
    for dl, dc in directions:
        for i in range(1, 4):
            mouvements.append((dl * i, dc * i))
    return mouvements, mouvements

def get_mouvements_bruts_fou():
    """Retourne les déplacements bruts (dr, dc) pour un Fou."""
    mouvements = []
    directions = [
        (-1, -1), (-1, 1), (1, -1), (1, 1)  # Diagonales
    ]
    for dl, dc in directions:
        for i in range(1, 4):
            mouvements.append((dl * i, dc * i))
    return mouvements, mouvements

def get_mouvements_bruts_cavalier():
    """Retourne les déplacements bruts (dr, dc) pour un Cavalier."""
    mouvements = [
        (-2, -1), (-2, 1), (-1, -2), (-1, 2),
        (1, -2), (1, 2), (2, -1), (2, 1)
    ]
    return mouvements, mouvements

def get_mouvements_bruts_reine_pion(couleur_piece, pos_depart):
    """
    Retourne les déplacements bruts (dr, dc) pour une Reine-Pion (Règle 2).
    La Reine-Pion peut avancer/reculer d'une case, prendre en diagonale.
    """
    mouvements = []
    prises = []
    
    # Mouvements droits (une case)
    mouvements.append((1, 0))  # Une case vers le bas
    mouvements.append((-1, 0)) # Une case vers le haut
    mouvements.append((0, 1))  # Une case vers la droite
    mouvements.append((0, -1)) # Une case vers la gauche
    
    # Prises diagonales (une case)
    prises.append((1, 1))
    prises.append((1, -1))
    prises.append((-1, 1))
    prises.append((-1, -1))

    return mouvements, prises


def get_mouvements_bruts_roi():
    """Retourne les déplacements bruts (dr, dc) pour un Roi."""
    mouvements = []
    for dr_r in [-1, 0, 1]:
        for dc_c in [-1, 0, 1]:
            if dr_r != 0 or dc_c != 0:
                mouvements.append((dr_r, dc_c))
    return mouvements, mouvements

# --- Fonction principale pour obtenir les mouvements bruts pour n'importe quelle pièce ---

def get_tous_mouvements_piece(type_piece, position_actuelle, couleur_piece):
    """
    Fonction principale qui redirige vers la bonne logique de mouvement BRUT
    (déplacements relatifs - dr, dc) en fonction du type de pièce.
    Ne tient PAS compte du plateau ni des validations de chemin/collision.

    Args:
        type_piece (str): Le type de la pièce (ex: 'Reine', 'Tour', 'Cavalier', 'Reine-Pion', 'Reine-Roi', 'Roi').
        position_actuelle (tuple): La position (ligne, colonne) actuelle de la pièce.
                                   Nécessaire pour le pion (double pas initial).
        couleur_piece (str): La couleur de la pièce ('Blanc' ou 'Noir').

    Returns:
        list: Une liste de tuples (dr, dc) représentant tous les déplacements
              relatifs possibles (théoriques) pour cette pièce.
    """
    if type_piece == 'Reine-Pion': # Le type 'Pion' n'existe pas en tant que tel, seulement 'Reine-Pion'
        return get_mouvements_bruts_reine_pion(couleur_piece, position_actuelle)
    elif type_piece == 'Tour':
        return get_mouvements_bruts_tour()
    elif type_piece == 'Fou':
        return get_mouvements_bruts_fou()
    elif type_piece == 'Cavalier':
        return get_mouvements_bruts_cavalier()
    elif type_piece == 'Reine':
        return get_mouvements_bruts_reine()
    elif type_piece == 'Roi' or type_piece == 'Reine-Roi': # Le 'Reine-Roi' se déplace comme un 'Roi'
        return get_mouvements_bruts_roi()
    
    print(f"Attention : Type de pièce non reconnu pour les mouvements bruts : {type_piece}")
    return [], []
