# Fichier : regles_jeu.py
# Ce module contient toutes les règles spécifiques du jeu Chessquito.

import plateau
import pieces
import operator

# --- Constantes d'évaluation ---

# Définition des valeurs des pièces 
VALEURS_PIECES = {
    'Cavalier': 3,
    'Fou': 2,
    'Tour': 4,
    'Reine': 5,
    'Reine-Pion': 1,
    'Reine-Roi': 15
}

# Cases centrales pour un plateau 4x4
CASES_CENTRALES = [(1, 1), (1, 2), (2, 1), (2, 2)]

# --- Fonctions d'évaluation ---

def evaluer_position_regle_1_et_2(plateau_actuel, couleur_ia, couleur_adversaire, nb_deplacements_sans_prise):
    """
    Évalue une position pour les Règles 1 et 2, en prenant en compte :
    - La valeur des pièces restantes
    - Le contrôle du centre
    - La protection du Roi/Reine-Pion
    """
    score = 0

    # 1. Évaluation de la valeur des pièces
    for r in range(plateau.TAILLE_PLATEAU):
        for c in range(plateau.TAILLE_PLATEAU):
            piece = plateau_actuel[r][c]
            if piece:
                valeur_base = VALEURS_PIECES.get(piece['type'], 0) # 0 si type inconnu

                if piece['couleur'] == couleur_ia:
                    score += valeur_base
                else:
                    score -= valeur_base
    
    # 2. Contrôle du centre
    for r_centre, c_centre in CASES_CENTRALES:
        piece = plateau_actuel[r_centre][c_centre]
        if piece:
            if piece['couleur'] == couleur_ia:
                score += 0.5 # Petit bonus pour l'IA si elle occupe le centre
            else:
                score -= 0.5 # Petite pénalité si l'adversaire occupe le centre

    # 3. Protection du Roi/Reine-Pion (détection d'échec)
    # On a besoin de savoir où sont les Rois/Reines-Pions.
    pos_roi_ia = None
    pos_roi_adv = None
    
    for r in range(plateau.TAILLE_PLATEAU):
        for c in range(plateau.TAILLE_PLATEAU):
            piece = plateau_actuel[r][c]
            if piece:
                # Vérifie pour 'Roi' (Règle 1) ou 'Reine-Pion' (Règle 2)
                if piece['type'] == 'Roi' or piece['type'] == 'Reine-Pion': 
                    if piece['couleur'] == couleur_ia:
                        pos_roi_ia = (r, c)
                    else:
                        pos_roi_adv = (r, c)
    
    # Vérifier si le Roi/Reine-Pion de l'IA est en échec (très mauvais)
    # On passe pieces.get_tous_mouvements_piece car est_roi_en_echec en a besoin.
    if pos_roi_ia and est_roi_en_echec(plateau_actuel, couleur_ia, pieces.get_tous_mouvements_piece):
        score -= 500 # Très lourd malus si notre roi est en échec

    # Vérifier si le Roi/Reine-Pion adverse est en échec (très bon)
    if pos_roi_adv and est_roi_en_echec(plateau_actuel, couleur_adversaire, pieces.get_tous_mouvements_piece):
        score += 500 # Gros bonus si le roi adverse est en échec

    # 4. Pénalité pour partie longue sans prise (pour encourager l'action)
    if nb_deplacements_sans_prise > 3: # Exemple: si plus de 3 coups sans prise, petit malus
        score -= (nb_deplacements_sans_prise - 3) * 0.1 # Pénalité progressive

    return score


def evaluer_position_regle_3(plateau_actuel, couleur_ia, couleur_adversaire, nb_deplacements_sans_prise, get_mouvements_bruts_piece_func):
    """
    Évalue une position pour la Règle 3 (Tour, Fou, Cavalier, Reine-Roi).
    """
    score = 0

    # 1. Valeur des pièces
    for r in range(plateau.TAILLE_PLATEAU):
        for c in range(plateau.TAILLE_PLATEAU):
            piece = plateau_actuel[r][c]
            if piece:
                valeur_base = VALEURS_PIECES.get(piece['type'], 0)
                if piece['couleur'] == couleur_ia:
                    score += valeur_base
                else:
                    score -= valeur_base

    # 2. Contrôle du centre
    for r_centre, c_centre in CASES_CENTRALES:
        piece = plateau_actuel[r_centre][c_centre]
        if piece:
            if piece['couleur'] == couleur_ia:
                score += 0.5
            else:
                score -= 0.5

    # 3. Protection du Reine-Roi
    pos_reine_roi_ia = None
    pos_reine_roi_adv = None
    
    for r in range(plateau.TAILLE_PLATEAU):
        for c in range(plateau.TAILLE_PLATEAU):
            piece = plateau_actuel[r][c]
            if piece and piece['type'] == 'Reine-Roi':
                if piece['couleur'] == couleur_ia:
                    pos_reine_roi_ia = (r, c)
                else:
                    pos_reine_roi_adv = (r, c)

    # Vérifier si le Reine-Roi de l'IA est en échec (très mauvais)
    if pos_reine_roi_ia and est_roi_en_echec(plateau_actuel, couleur_ia, get_mouvements_bruts_piece_func):
        score -= 500

    # Vérifier si le Reine-Roi adverse est en échec (très bon)
    if pos_reine_roi_adv and est_roi_en_echec(plateau_actuel, couleur_adversaire, get_mouvements_bruts_piece_func):
        score += 500
        
    # 4. Pénalité pour partie longue sans prise
    if nb_deplacements_sans_prise > 3:
        score -= (nb_deplacements_sans_prise - 3) * 0.1

    return score


# --- Fonctions utilitaires pour les règles ---

def est_roi_en_echec(plateau_actuel, couleur_roi, get_mouvements_bruts_piece_func):
    """
    Vérifie si le Roi (ou Reine-Roi) d'une certaine couleur est en échec.
    Args:
        plateau_actuel (list): L'état actuel du plateau.
        couleur_roi (str): La couleur du roi à vérifier ('Blanc' ou 'Noir').
        get_mouvements_bruts_piece_func (function): Fonction qui retourne les déplacements
                                                    et captures brutes d'une pièce.
    Returns:
        bool: True si le roi est en échec, False sinon.
    """
    roi_pos = None
    # 1. Trouver la position du Roi (ou Reine-Roi)
    for r in range(plateau.TAILLE_PLATEAU):
        for c in range(plateau.TAILLE_PLATEAU):
            piece = plateau_actuel[r][c]
            if piece and piece['couleur'] == couleur_roi and piece['type'] in ('Roi', 'Reine-Roi'):
                roi_pos = (r, c)
                break
        if roi_pos:
            break

    if roi_pos is None:
        # Roi capturé = pas en échec
        return False

    couleur_adverse = 'Noir' if couleur_roi == 'Blanc' else 'Blanc'

    # 2. Parcourir toutes les pièces adverses
    for r_att in range(plateau.TAILLE_PLATEAU):
        for c_att in range(plateau.TAILLE_PLATEAU):
            piece_attaquante = plateau_actuel[r_att][c_att]
            if piece_attaquante and piece_attaquante['couleur'] == couleur_adverse:
                position = (r_att, c_att)
                mouvements, captures = get_mouvements_bruts_piece_func(piece_attaquante['type'], position, piece_attaquante['couleur'])
                for mouvement in captures:
                    if tuple(map(operator.add, position, mouvement)) == roi_pos:
                        return True
    return False



# --- Fonctions de vérification de fin de partie par règle ---

def calculer_valeur_pieces_totale(plateau_actuel, couleur):
    """
    Calcule la valeur totale des pièces d'une certaine couleur sur le plateau.
    """
    valeur_totale = 0
    for r in range(plateau.TAILLE_PLATEAU):
        for c in range(plateau.TAILLE_PLATEAU):
            piece = plateau_actuel[r][c]
            if piece and piece['couleur'] == couleur:
                valeur_totale += VALEURS_PIECES.get(piece['type'], 0)
    return valeur_totale

# --- Fonctions de vérification de fin de partie par règle ---

def verifier_fin_partie_regle_1_et_2(plateau_actuel, nb_deplacements_sans_prise, *args):
    """
    Règle 1: Fin si toutes les pièces d'un joueur sont capturées ou 5 coups sans prise.
    Args:
        plateau_actuel (list): L'état actuel du plateau.
        nb_deplacements_sans_prise (int): Nombre de demi-coups consécutifs sans prise.
        *args: Non utilisés pour cette règle, mais présents pour une signature cohérente.
    Returns:
        tuple: (partie_finie (bool), gagnant (str ou None), raison (str))
    """
    pieces_blanches = 0
    pieces_noires = 0
    for r in range(plateau.TAILLE_PLATEAU):
        for c in range(plateau.TAILLE_PLATEAU):
            piece = plateau_actuel[r][c]
            if piece:
                if piece['couleur'] == 'Blanc':
                    pieces_blanches += 1
                else:
                    pieces_noires += 1

    if pieces_blanches == 0:
        return True, 'Noir', "Toutes les pièces blanches ont été capturées."
    if pieces_noires == 0:
        return True, 'Blanc', "Toutes les pièces noires ont été capturées."

    if nb_deplacements_sans_prise >= 5: # 5 coups complets (10 demi-coups)
        valeur_blanc = calculer_valeur_pieces_totale(plateau_actuel, 'Blanc')
        valeur_noir = calculer_valeur_pieces_totale(plateau_actuel, 'Noir')
        
        if valeur_blanc > valeur_noir:
            return True, 'Blanc', f"Cinq coups consécutifs sans prise. Blanc gagne par valeur de pièces ({valeur_blanc} vs {valeur_noir})."
        elif valeur_noir > valeur_blanc:
            return True, 'Noir', f"Cinq coups consécutifs sans prise. Noir gagne par valeur de pièces ({valeur_noir} vs {valeur_blanc})."
        else:
            return True, None, "Cinq coups consécutifs sans prise. Match nul par valeur de pièces égale."

    return False, None, None


def verifier_fin_partie_regle_3(plateau_actuel, nb_deplacements_sans_prise,
                                get_mouvements_bruts_piece_func, faire_un_coup_func,
                                obtenir_tous_coups_legaux_func, couleur_du_joueur_qui_doit_jouer):
    """
    Règle 3: Fin par échec et mat / pat ou 5 coups sans prise.
    Args:
        plateau_actuel (list): L'état actuel du plateau.
        nb_deplacements_sans_prise (int): Nombre de demi-coups consécutifs sans prise.
        get_mouvements_bruts_piece_func (function): Fonction pour obtenir les mouvements bruts des pièces.
        faire_un_coup_func (function): Fonction pour simuler un coup.
        obtenir_tous_coups_legaux_func (function): Fonction pour obtenir tous les coups légaux.
        couleur_du_joueur_qui_doit_jouer (str): La couleur du joueur dont c'est le tour.
    Returns:
        tuple: (partie_finie (bool), gagnant (str ou None), raison (str))
    """
    
    # 1. Vérification de la règle des 5 coups sans prise
    if nb_deplacements_sans_prise >= 5: # 5 coups complets (10 demi-coups)
        valeur_blanc = calculer_valeur_pieces_totale(plateau_actuel, 'Blanc')
        valeur_noir = calculer_valeur_pieces_totale(plateau_actuel, 'Noir')
        
        if valeur_blanc > valeur_noir:
            return True, 'Blanc', f"Cinq coups consécutifs sans prise. Blanc gagne par valeur de pièces ({valeur_blanc} vs {valeur_noir})."
        elif valeur_noir > valeur_blanc:
            return True, 'Noir', f"Cinq coups consécutifs sans prise. Noir gagne par valeur de pièces ({valeur_noir} vs {valeur_blanc})."
        else:
            return True, None, "Cinq coups consécutifs sans prise. Match nul par valeur de pièces égale."

    # 2. Vérification d'échec et mat / pat
    coups_legaux_pour_tour = obtenir_tous_coups_legaux_func(
        plateau_actuel,
        couleur_du_joueur_qui_doit_jouer,
        3, # Regle 3 ID
        get_mouvements_bruts_piece_func,
        faire_un_coup_func,
        # Ici, on passe la fonction de vérification de fin de partie par défaut pour Minimax,
        # car ce n'est pas utilisé pour la logique d'échec direct dans obtenir_tous_coups_legaux.
        # Si on n'a pas de "fonction par défaut", on peut passer None.
        # Mais pour être sûr, passons une lambda qui ne fait rien ou la fonction la plus simple.
        # Ou, mieux, faisons en sorte que `obtenir_tous_coups_legaux` ignore ces args si elle n'en a pas besoin pour sa logique interne.
        lambda p, n, *a: (False, None, None), # Fonction "dummy" pour éviter la récursion et les erreurs
        [] # Liste d'arguments vide pour la fonction "dummy"
    )

    # Vérifier si le joueur dont c'est le tour a des coups légaux
    if not coups_legaux_pour_tour:
        # Le joueur n'a pas de coups légaux.
        # Vérifier si son Roi/Reine-Roi est en échec.
        if est_roi_en_echec(plateau_actuel, couleur_du_joueur_qui_doit_jouer, get_mouvements_bruts_piece_func):
            # C'est un échec et mat
            gagnant = 'Noir' if couleur_du_joueur_qui_doit_jouer == 'Blanc' else 'Blanc'
            return True, gagnant, f"Échec et mat pour {couleur_du_joueur_qui_doit_jouer}."
        else:
            # C'est un pat
            return True, None, "Pat (match nul)."

    return False, None, None
