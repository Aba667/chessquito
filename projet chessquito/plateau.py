# Fichier : plateau.py

TAILLE_PLATEAU = 4 

def creer_plateau_vide():
    """
    Crée un nouveau plateau de jeu Chessquito vide.
    On représente le plateau comme une liste de listes, où chaque sous-liste est une ligne.
    Chaque élément (case) peut être None (vide) ou un dictionnaire représentant une pièce.
    """
    # On crée une liste de 4 listes, et chaque sous-liste contient 4 'None' (cases vides).
    # C'est une façon simple de faire un tableau 2D.
    plateau = [[None for _ in range(TAILLE_PLATEAU)] for _ in range(TAILLE_PLATEAU)]
    return plateau

def afficher_plateau(plateau): # <-- Assure-toi que cette fonction est là !
    """
    Affiche l'état actuel du plateau de jeu dans la console.
    Ceci est super utile pour le débogage et pour voir ce qui se passe.
    On utilise les lettres pour les colonnes et les chiffres pour les lignes,
    comme convenu (A1, B2, etc.).
    """
    # Définition des lettres pour les colonnes
    colonnes_labels = ['A ', 'B ', 'C ', 'D ']

    # Affichage des labels de colonnes en haut
    print("\n   " + " ".join(colonnes_labels))
    print("  " + "---" * TAILLE_PLATEAU) # Petite ligne de séparation

    # Parcours du plateau pour afficher chaque ligne
    # On commence par la ligne du haut (index 0) et on descend.
    for r in range(TAILLE_PLATEAU):
        # Pour les labels de ligne, on affiche (r+1) pour avoir 1, 2, 3, 4 au lieu de 0, 1, 2, 3
        ligne_str = f"{r + 1} |"
        for c in range(TAILLE_PLATEAU):
            piece_sur_case = plateau[r][c]
            if piece_sur_case:
                # Si une pièce est sur la case, on affiche une abréviation
                # On met la première lettre de la couleur + la première lettre du type de pièce
                # Par ex: 'BR' pour Reine Blanche, 'NT' pour Tour Noire.
                couleur_abbr = piece_sur_case['couleur'][0]
                type_abbr = ''
                if piece_sur_case['type'] == 'Reine':
                    type_abbr = 'R'
                elif piece_sur_case['type'] == 'Tour':
                    type_abbr = 'T'
                elif piece_sur_case['type'] == 'Fou':
                    type_abbr = 'F'
                elif piece_sur_case['type'] == 'Cavalier':
                    type_abbr = 'C'
                elif piece_sur_case['type'] == 'Reine-Pion': # Pour Reine-Pion
                    type_abbr = 'P'
                elif piece_sur_case['type'] == 'Reine-Roi': # Pour Reine-Roi
                    type_abbr = 'K' # 'K' comme King (Roi en anglais)
                
                ligne_str += f"{couleur_abbr}{type_abbr} "
            else:
                # Si la case est vide, on affiche '--'
                ligne_str += "-- "
        print(ligne_str)

    print("  " + "---" * TAILLE_PLATEAU)

def est_case_valide(ligne, colonne):
    """Vérifie si une coordonnée (ligne, colonne) est bien sur le plateau 4x4."""
    return 0 <= ligne < 4 and 0 <= colonne < 4

def placer_piece(plateau, type_piece, couleur_piece, ligne, colonne):
    """
    Place une nouvelle pièce sur le plateau à une position donnée.
    Cette fonction est surtout utilisée pendant la phase initiale de placement.

    Args:
        plateau (list de listes): Le plateau de jeu actuel.
        type_piece (str): Le type de pièce (ex: 'Reine', 'Tour').
        couleur_piece (str): La couleur de la pièce ('Blanc' ou 'Noir').
        ligne (int): L'index de la ligne (0 à 3).
        colonne (int): L'index de la colonne (0 à 3).

    Returns:
        bool: True si la pièce a pu être placée, False si la case est déjà occupée
              ou hors des limites.
    """
    if not (0 <= ligne < TAILLE_PLATEAU and 0 <= colonne < TAILLE_PLATEAU):
        print(f"Erreur: La position ({ligne}, {colonne}) est hors du plateau.")
        return False
    
    if plateau[ligne][colonne] is not None:
        print(f"Erreur: La case ({ligne}, {colonne}) est déjà occupée.")
        return False
    
    # Créer le dictionnaire de la pièce
    piece_a_placer = {'type': type_piece, 'couleur': couleur_piece}
    plateau[ligne][colonne] = piece_a_placer
    return True

def faire_un_coup(plateau, pos_depart, pos_arrivee):
    """
    Effectue un mouvement de pièce sur le plateau, incluant la capture.
    Ceci est la fonction clé pour appliquer les décisions de l'IA.

    Args:
        plateau (list de listes): L'état actuel du plateau.
        pos_depart (tuple): La position (ligne, colonne) de la pièce à déplacer.
        pos_arrivee (tuple): La position (ligne, colonne) de la case cible.

    Returns:
        tuple: (nouveau_plateau, piece_captur_si_existe).
               nouveau_plateau est une nouvelle copie du plateau avec le coup appliqué.
               piece_capturee_si_existe est le dictionnaire de la pièce capturée, ou None.
               Renvoie (None, None) si le coup n'est pas valide (par exemple, pas de pièce au départ).
    """
    l_dep, c_dep = pos_depart
    l_arr, c_arr = pos_arrivee

    # Vérification des coordonnées (au cas où, même si les mouvements devraient être filtrés avant)
    if not (0 <= l_dep < TAILLE_PLATEAU and 0 <= c_dep < TAILLE_PLATEAU and
            0 <= l_arr < TAILLE_PLATEAU and 0 <= c_arr < TAILLE_PLATEAU):
        print(f"Débogage: Coordonnées de coup invalides: {pos_depart} -> {pos_arrivee}")
        return None, None # Coup hors plateau

    piece_a_deplacer = plateau[l_dep][c_dep]
    if piece_a_deplacer is None:
        # Pas de pièce à déplacer à la position de départ. Cela ne devrait pas arriver
        # si les mouvements légaux sont correctement générés.
        print(f"Débogage: Pas de pièce à la position de départ {pos_depart}.")
        return None, None

    # On crée une copie du plateau pour ne pas modifier l'original directement.
    # C'est important pour l'algorithme Alpha-Beta qui explore des "scénarios".
    nouveau_plateau = [list(ligne) for ligne in plateau] # Copie de la liste de listes

    piece_capturee = nouveau_plateau[l_arr][c_arr] # Y a-t-il une pièce sur la case d'arrivée ?

    # Appliquer le déplacement
    nouveau_plateau[l_arr][c_arr] = piece_a_deplacer
    nouveau_plateau[l_dep][c_dep] = None # La case de départ devient vide

    return nouveau_plateau, piece_capturee

def coords_vers_indices(coords_str):
    """
    Convertit une chaîne de caractères (ex: "A1") en indices (ligne, colonne).
    Attention: A1 -> (0,0), B1 -> (0,1), etc.
    """
    if len(coords_str) != 2:
        return None
    
    col_char = coords_str[0].upper()
    row_char = coords_str[1]

    col_index = ord(col_char) - ord('A') # 'A' est 0, 'B' est 1...
    row_index = int(row_char) - 1       # '1' est 0, '2' est 1...

    if not (0 <= col_index < TAILLE_PLATEAU and 0 <= row_index < TAILLE_PLATEAU):
        return None # Coordonnées invalides

    return (row_index, col_index)

def indices_vers_coords(ligne, colonne): # <-- Assure-toi que cette fonction est là !
    """
    Convertit des indices (ligne, colonne) en chaîne de caractères (ex: "A1").
    """
    if not (0 <= ligne < TAILLE_PLATEAU and 0 <= colonne < TAILLE_PLATEAU):
        return None
    
    col_char = chr(ord('A') + colonne)
    row_char = str(ligne + 1)
    
    return col_char + row_char
# --- Fonctions de mouvement pour chaque type de pièce ---

def get_mouvements_reine(plateau, pos_depart, couleur_piece):
    """
    Retourne la liste des mouvements légaux pour une Reine.
    Une Reine se déplace dans toutes les directions (horizontale, verticale, diagonale)
    d'autant de cases qu'elle veut, sans sauter par-dessus les pièces.
    """
    mouvements = []
    directions = [
        (-1, 0), (1, 0), (0, -1), (0, 1),  # Horizontal et Vertical
        (-1, -1), (-1, 1), (1, -1), (1, 1)  # Diagonales
    ]

    for dl, dc in directions:
        for i in range(1, 4): # Sur un 4x4, la max distance est 3 cases.
            nl, nc = pos_depart[0] + dl * i, pos_depart[1] + dc * i

            if not est_case_valide(nl, nc):
                break # On sort du plateau, cette direction est finie

            case_cible = plateau[nl][nc]

            if case_cible is None:
                # Case vide, on peut se déplacer.
                mouvements.append({'type': 'deplacement', 'start_pos': pos_depart, 'target_pos': (nl, nc)})
            elif case_cible['couleur'] != couleur_piece:
                # Case occupée par une pièce adverse, on peut capturer.
                mouvements.append({'type': 'capture', 'start_pos': pos_depart, 'target_pos': (nl, nc), 'captured_piece': case_cible})
                break # Après une capture, on ne peut pas aller plus loin dans cette direction
            else:
                # Case occupée par une pièce de la même couleur, on ne peut pas passer ni capturer.
                break # Cette direction est bloquée

    return mouvements

def get_mouvements_tour(plateau, pos_depart, couleur_piece):
    """
    Retourne la liste des mouvements légaux pour une Tour.
    Une Tour se déplace horizontalement et verticalement.
    """
    mouvements = []
    directions = [
        (-1, 0), (1, 0), (0, -1), (0, 1)  # Horizontal et Vertical
    ]

    for dl, dc in directions:
        for i in range(1, 4): # Max 3 cases sur un 4x4
            nl, nc = pos_depart[0] + dl * i, pos_depart[1] + dc * i

            if not est_case_valide(nl, nc):
                break

            case_cible = plateau[nl][nc]

            if case_cible is None:
                mouvements.append({'type': 'deplacement', 'start_pos': pos_depart, 'target_pos': (nl, nc)})
            elif case_cible['couleur'] != couleur_piece:
                mouvements.append({'type': 'capture', 'start_pos': pos_depart, 'target_pos': (nl, nc), 'captured_piece': case_cible})
                break
            else:
                break
    return mouvements

def get_mouvements_fou(plateau, pos_depart, couleur_piece):
    """
    Retourne la liste des mouvements légaux pour un Fou.
    Un Fou se déplace uniquement en diagonale.
    """
    mouvements = []
    directions = [
        (-1, -1), (-1, 1), (1, -1), (1, 1)  # Diagonales
    ]

    for dl, dc in directions:
        for i in range(1, 4): # Max 3 cases sur un 4x4
            nl, nc = pos_depart[0] + dl * i, pos_depart[1] + dc * i

            if not est_case_valide(nl, nc):
                break

            case_cible = plateau[nl][nc]

            if case_cible is None:
                mouvements.append({'type': 'deplacement', 'start_pos': pos_depart, 'target_pos': (nl, nc)})
            elif case_cible['couleur'] != couleur_piece:
                mouvements.append({'type': 'capture', 'start_pos': pos_depart, 'target_pos': (nl, nc), 'captured_piece': case_cible})
                break
            else:
                break
    return mouvements

def get_mouvements_cavalier(plateau, pos_depart, couleur_piece):
    """
    Retourne la liste des mouvements légaux pour un Cavalier.
    Un Cavalier se déplace en "L" (2 cases dans une direction puis 1 case perpendiculairement)
    et peut sauter par-dessus les autres pièces. Il ne prend que sur la case d'arrivée.
    """
    mouvements = []
    # Les 8 mouvements possibles en "L"
    sauts_cavalier = [
        (-2, -1), (-2, 1), (-1, -2), (-1, 2),
        (1, -2), (1, 2), (2, -1), (2, 1)
    ]

    for dl, dc in sauts_cavalier:
        nl, nc = pos_depart[0] + dl, pos_depart[1] + dc

        if not est_case_valide(nl, nc):
            continue # Ce saut sort du plateau, on passe au suivant

        case_cible = plateau[nl][nc]

        if case_cible is None:
            # Case vide, on peut se déplacer.
            mouvements.append({'type': 'deplacement', 'start_pos': pos_depart, 'target_pos': (nl, nc)})
        elif case_cible['couleur'] != couleur_piece:
            # Case occupée par une pièce adverse, on peut capturer.
            mouvements.append({'type': 'capture', 'start_pos': pos_depart, 'target_pos': (nl, nc), 'captured_piece': case_cible})
        # Si c'est une pièce de la même couleur, on ne peut pas y aller (ni capturer).
        # Le cavalier n'est pas bloqué par les pièces intermédiaires, seulement par la case d'arrivée.

    return mouvements

def get_mouvements_pion(plateau, pos_depart, couleur_piece):
    """
    Retourne la liste des mouvements légaux pour un Pion (variante Reine-Pion).
    Le Pion de Chessquito est spécial: il avance ou recule d'une case,
    et prend en diagonale sur les cases adjacentes.
    """
    mouvements = []
    l_dep, c_dep = pos_depart

    # Déplacements avant/arrière d'une case
    deplacements_normaux = [
        (l_dep + 1, c_dep), (l_dep - 1, c_dep), # Avancer/Reculer
        (l_dep, c_dep + 1), (l_dep, c_dep - 1)  # Gauche/Droite (si autorisé pour ce pion)
    ]
    # Les règles du projet disent "avancer ou reculer d'une seule case" et "ne prend qu'en diagonale".
    # Cela implique un mouvement non capturant verticalement/horizontalement et capturant en diagonale.
    # Dans les échecs classiques, le pion ne bouge que vers l'avant. Ici, il semble plus libre.
    # Je vais interpréter "avancer ou reculer d'une seule case" comme uniquement verticalement.
    # S'il peut aussi bouger horizontalement sans prendre, il faudra ajouter des directions.
    # Pour l'instant, je me base sur "avancer ou reculer" => donc juste sur la même colonne.

    # Mouvements non-capturants (vertical uniquement, une case)
    possible_moves_straight = [(l_dep + 1, c_dep), (l_dep - 1, c_dep)]
    
    for nl, nc in possible_moves_straight:
        if est_case_valide(nl, nc) and plateau[nl][nc] is None:
            mouvements.append({'type': 'deplacement', 'start_pos': pos_depart, 'target_pos': (nl, nc)})

    # Captures en diagonale (une case)
    possible_captures_diag = [
        (l_dep + 1, c_dep + 1), (l_dep + 1, c_dep - 1),
        (l_dep - 1, c_dep + 1), (l_dep - 1, c_dep - 1)
    ]

    for nl, nc in possible_captures_diag:
        if est_case_valide(nl, nc):
            case_cible = plateau[nl][nc]
            if case_cible and case_cible['couleur'] != couleur_piece:
                mouvements.append({'type': 'capture', 'start_pos': pos_depart, 'target_pos': (nl, nc), 'captured_piece': case_cible})

    return mouvements


def get_mouvements_roi(plateau, pos_depart, couleur_piece):
    """
    Retourne la liste des mouvements légaux pour un Roi (ou la Reine-Roi dans la règle 3).
    Un Roi se déplace d'une seule case dans toutes les directions.
    """
    mouvements = []
    # Les 8 directions possibles pour un déplacement d'une case
    directions_roi = [
        (-1, 0), (1, 0), (0, -1), (0, 1),
        (-1, -1), (-1, 1), (1, -1), (1, 1)
    ]

    for dl, dc in directions_roi:
        nl, nc = pos_depart[0] + dl, pos_depart[1] + dc

        if not est_case_valide(nl, nc):
            continue # Hors plateau

        case_cible = plateau[nl][nc]

        if case_cible is None:
            mouvements.append({'type': 'deplacement', 'start_pos': pos_depart, 'target_pos': (nl, nc)})
        elif case_cible['couleur'] != couleur_piece:
            mouvements.append({'type': 'capture', 'start_pos': pos_depart, 'target_pos': (nl, nc), 'captured_piece': case_cible})
        # Si la case est occupée par une pièce de la même couleur, on ne peut pas y aller.

    return mouvements

# --- Fonction principale pour obtenir les mouvements d'une pièce donnée ---

def get_tous_mouvements_piece(plateau, pos_depart, type_piece, couleur_piece):
    """
    Fonction principale qui redirige vers la bonne logique de mouvement
    en fonction du type de pièce.

    Args:
        plateau (list de listes): L'état actuel du plateau.
        pos_depart (tuple): La position (ligne, colonne) de la pièce dont on veut les mouvements.
        type_piece (str): Le type de la pièce (ex: 'Reine', 'Tour', 'Cavalier', 'Fou', 'Pion', 'Reine-Roi').
        couleur_piece (str): La couleur de la pièce ('Blanc' ou 'Noir').

    Returns:
        list: Une liste de dictionnaires, chaque dictionnaire représentant un mouvement légal possible.
              Ex: [{'type': 'deplacement', 'start_pos': (0,0), 'target_pos': (0,1)},
                   {'type': 'capture', 'start_pos': (0,0), 'target_pos': (1,0), 'captured_piece': {...}}]
    """
def coords_vers_indices(col_char, row_num):
    """
    Convertit une coordonnée de type "A1" en indices (ligne, colonne).
    Ex: 'A', 1 -> (0, 0)
        'B', 2 -> (1, 1)
    """
    # Assumant que A=0, B=1, C=2, D=3
    col_index = ord(col_char.upper()) - ord('A')
    # Les numéros de ligne sont souvent 1-basés, mais les indices 0-basés
    row_index = row_num - 1
    return row_index, col_index

def indices_vers_coords(row_index, col_index):
    """
    Convertit des indices (ligne, colonne) en coordonnées de type "A1".
    Ex: (0, 0) -> "A1"
    """
    col_char = chr(ord('A') + col_index)
    row_num = row_index + 1
    return f"{col_char}{row_num}"
    

    # Une petite astuce pour appeler la bonne fonction dynamiquement
    # S'il y a une "Reine-Roi", elle se comporte comme un "Roi".
    if type_piece == 'Reine-Roi':
        return get_mouvements_roi(plateau, pos_depart, couleur_piece)
    # S'il y a une "Reine-Pion", elle se comporte comme un "Pion".
    elif type_piece == 'Reine-Pion':
        return get_mouvements_pion(plateau, pos_depart, couleur_piece)
    
    # Pour les autres types de pièces, on appelle la fonction correspondante
    if type_piece == 'Reine':
        return get_mouvements_reine(plateau, pos_depart, couleur_piece)
    elif type_piece == 'Tour':
        return get_mouvements_tour(plateau, pos_depart, couleur_piece)
    elif type_piece == 'Fou':
        return get_mouvements_fou(plateau, pos_depart, couleur_piece)
    elif type_piece == 'Cavalier':
        return get_mouvements_cavalier(plateau, pos_depart, couleur_piece)
    # TODO: Ajouter un cas pour le 'Pion' si une règle utilise un pion standard (non Reine-Pion)

    # Si on arrive ici, c'est qu'on a un type de pièce non géré.
    print(f"Attention : Type de pièce non reconnu : {type_piece}")
    return []
