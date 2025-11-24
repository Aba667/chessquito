# Fichier: ia_player.py

import random
import time
import plateau
import pieces
import regles_jeu # Assurez-vous que cet import est présent

# Constante de profondeur pour l'algorithme Minimax
PROFONDEUR_MAX_MINIMAX = 5

def choisir_placement_initial(plateau_actuel, couleur_joueur, type_piece_a_placer):
    """
    L'IA choisit une position initiale aléatoire pour placer une pièce,
    en évitant de mettre le roi adverse en échec.
    """
    cases_vides = []
    for r in range(plateau.TAILLE_PLATEAU):
        for c in range(plateau.TAILLE_PLATEAU):
            if plateau_actuel[r][c] is None:
                cases_vides.append((r, c))

    if not cases_vides:
        return None, None

    # Obtenir la couleur du roi adverse
    couleur_roi_adverse = 'Noir' if couleur_joueur == 'Blanc' else 'Blanc'

    # Filtrer les cases qui ne mettent pas le roi adverse en échec
    cases_valides = []
    for pos in cases_vides:
        # Copier le plateau
        plateau_simule = [row[:] for row in plateau_actuel]
        # Placer la pièce sur la case
        plateau_simule[pos[0]][pos[1]] = {"type": type_piece_a_placer, "couleur": couleur_joueur}
        # Vérifier si cela met le roi adverse en échec
        if not regles_jeu.est_roi_en_echec(plateau_simule, couleur_roi_adverse, pieces.get_tous_mouvements_piece):
            cases_valides.append(pos)

    if not cases_valides:
        return None, None  # Aucune position valide trouvée

    # Si c'est la Reine-Roi, privilégier le centre
    if type_piece_a_placer == 'Reine-Roi':
        central_spots = [pos for pos in cases_valides if pos in regles_jeu.CASES_CENTRALES]
        if central_spots:
            return type_piece_a_placer, random.choice(central_spots)

    # Sinon choisir une position valide aléatoire
    return type_piece_a_placer, random.choice(cases_valides)


def obtenir_tous_coups_legaux(plateau_actuel, couleur_joueur, regle_choisie_id,
                              get_mouvements_bruts_piece_func, faire_un_coup_func,
                              verifier_fin_func, args_verifier_fin_func_base):
    """
    Génère tous les coups légaux pour un joueur donné sur le plateau actuel.
    Un coup est légal s'il ne met pas ou ne laisse pas le Roi/Reine-Roi en échec.
    """
    coups_legaux = []

    for r_dep in range(plateau.TAILLE_PLATEAU):
        for c_dep in range(plateau.TAILLE_PLATEAU):
            piece = plateau_actuel[r_dep][c_dep]

            if piece and piece['couleur'] == couleur_joueur:
                deplacements, captures = get_mouvements_bruts_piece_func(piece['type'], (r_dep, c_dep), piece['couleur'])

                for dr, dc in deplacements + captures:
                    r_arr, c_arr = r_dep + dr, c_dep + dc

                    # Vérifier si la position d'arrivée est dans le plateau
                    if not (0 <= r_arr < plateau.TAILLE_PLATEAU and 0 <= c_arr < plateau.TAILLE_PLATEAU):
                        continue

                    piece_cible = plateau_actuel[r_arr][c_arr]

                    # Déterminer si le coup est autorisé selon s'il s'agit d'un déplacement ou d'une capture
                    if piece_cible is None:
                        if (dr, dc) not in deplacements:
                            continue  # Ne peut se déplacer ici que par capture
                    else:
                        if piece_cible['couleur'] == couleur_joueur:
                            continue  # Ne peut pas capturer sa propre pièce
                        if (dr, dc) not in captures:
                            continue  # Ne peut pas capturer sur cette case

                    # Vérifier que le chemin est libre pour les pièces à longue portée
                    if piece['type'] in ['Tour', 'Fou', 'Reine', 'Reine-Roi']:
                        if not pieces.est_chemin_libre(plateau_actuel, (r_dep, c_dep), (r_arr, c_arr)):
                            continue

                    # Simuler le coup
                    plateau_apres_coup = [row[:] for row in plateau_actuel]
                    nouveau_plateau, piece_capturee = faire_un_coup_func(plateau_apres_coup, (r_dep, c_dep), (r_arr, c_arr))

                    # Vérifier que le Roi/Reine-Roi n'est pas en échec après ce coup
                    if not regles_jeu.est_roi_en_echec(nouveau_plateau, couleur_joueur, get_mouvements_bruts_piece_func):
                        coups_legaux.append({
                            'pos_depart': (r_dep, c_dep),
                            'pos_arrivee': (r_arr, c_arr),
                            'piece_type': piece['type'],
                            'piece_capturee': piece_cible['type'] if piece_cible else None
                        })

    return coups_legaux


def minimax_alphabeta(plateau_courant, profondeur, alpha, beta, joueur_maximise,
                      nb_deplacements_sans_prise_glob, regle_choisie_id,
                      evaluer_position_func, verifier_fin_func,
                      get_mouvements_bruts_piece_func, faire_un_coup_func,
                      obtenir_tous_coups_legaux_func,
                      args_verifier_fin_func_base, # args pour verifier_fin_func (sans la couleur et obtenir_tous_coups_legaux_func si R3)
                      couleur_joueur_maximise, couleur_joueur_minimise):
    """
    Implémentation de l'algorithme Minimax avec élagage Alpha-Beta.
    """
    
    # Préparer les arguments pour la fonction de vérification de fin de partie
    # Cela inclut les fonctions nécessaires pour Règle 3
    args_for_verifier_fin_call = list(args_verifier_fin_func_base)
    if regle_choisie_id == 3:
        # Pour la Règle 3, verifier_fin_partie_regle_3 a besoin de obtenir_tous_coups_legaux_func et la couleur du joueur
        args_for_verifier_fin_call.append(obtenir_tous_coups_legaux_func)
        # La couleur passée à verifier_fin_func doit être celle du joueur DONT C'EST LE TOUR
        args_for_verifier_fin_call.append(couleur_joueur_maximise if joueur_maximise else couleur_joueur_minimise)

    # Vérification de l'état terminal (fin de partie ou profondeur max atteinte)
    partie_finie, gagnant, raison = verifier_fin_func(
        plateau_courant,
        nb_deplacements_sans_prise_glob,
        *args_for_verifier_fin_call
    )

    if partie_finie:
        if gagnant == couleur_joueur_maximise:
            # Plus la partie est finie rapidement (profondeur élevée), mieux c'est
            return 1000000000 + profondeur, None
        elif gagnant == couleur_joueur_minimise:
            # Plus la partie est finie rapidement (profondeur élevée), pire c'est
            return -1000000000 - profondeur, None
        else: # Match nul
            return 0, None # Valeur neutre pour un match nul

    if profondeur == 0:
        # Profondeur maximale atteinte, évaluer la position
        if regle_choisie_id == 3:
            return evaluer_position_func(
                plateau_courant,
                couleur_joueur_maximise if joueur_maximise else couleur_joueur_minimise,
                couleur_joueur_minimise if joueur_maximise else couleur_joueur_maximise,
                nb_deplacements_sans_prise_glob,
                get_mouvements_bruts_piece_func # Argument supplémentaire pour la Règle 3
            ), None
        else: # Règle 1 ou 2
            return evaluer_position_func(
                plateau_courant,
                couleur_joueur_maximise if joueur_maximise else couleur_joueur_minimise,
                couleur_joueur_minimise if joueur_maximise else couleur_joueur_maximise,
                nb_deplacements_sans_prise_glob
            ), None

    if joueur_maximise:
        max_eval = -float('inf')
        meilleur_coup = None # Sera initialisé avec le premier coup valide
        couleur_du_tour = couleur_joueur_maximise
    else: # Joueur minimisant
        min_eval = float('inf')
        meilleur_coup = None # Sera initialisé avec le premier coup valide
        couleur_du_tour = couleur_joueur_minimise

    # Génération des coups légaux pour le joueur actuel dans l'arbre Minimax
    # Les args pour verifier_fin_func passés à obtenir_tous_coups_legaux
    # doivent être adaptés à ce qu'elle reçoit si elle appelle verifier_fin_func.
    # Dans `obtenir_tous_coups_legaux`, `verifier_fin_func` est utilisé pour la récursion de minimax
    # lors de la validation des coups légaux, non pour la détection directe de Mat/Pat.
    # Pour la règle 3, `verifier_fin_func` dans `obtenir_tous_coups_legaux` recevra
    # get_mouvements_bruts_piece_func, faire_un_coup_func, obtenir_tous_coups_legaux_func, couleur_du_joueur_qui_doit_jouer
    # Donc, on passe la même structure d'arguments que celle passée à verifier_fin_func au début de minimax.
    
    args_for_obtenir_legal_moves_subcall = list(args_verifier_fin_func_base)
    if regle_choisie_id == 3:
        args_for_obtenir_legal_moves_subcall.append(obtenir_tous_coups_legaux_func)
        args_for_obtenir_legal_moves_subcall.append(couleur_du_tour) # La couleur du joueur pour qui on cherche les coups légaux

    coups_possibles = obtenir_tous_coups_legaux_func(
        plateau_courant,
        couleur_du_tour,
        regle_choisie_id,
        get_mouvements_bruts_piece_func,
        faire_un_coup_func,
        verifier_fin_func, # verifier_fin_func est passée pour la cohérence, même si elle n'est pas appelée de la même manière pour valider les coups.
        args_for_obtenir_legal_moves_subcall
    )
    
    if not coups_possibles:
        # Si aucun coup possible, et que `partie_finie` n'était pas True au début (donc pas un échec et mat / pat)
        # Cela indique une situation de Pat ou un problème. Pour Minimax, c'est généralement un nul.
        return 0, None 
        # Note: Les conditions d'échec et mat / pat sont normalement gérées par `verifier_fin_func`
        # au début de cette fonction. Si on arrive ici sans coups, c'est un pat.

    # *** CORRECTION DE L'INITIALISATION DE MEILLEUR_COUP ***
    # Si des coups sont possibles, initialiser meilleur_coup avec le premier.
    # Cela garantit qu'un coup est toujours retourné, même si toutes les évaluations sont égales.
    meilleur_coup = coups_possibles[0] 
    # ******************************************************

    random.shuffle(coups_possibles) # Mélanger pour ajouter un peu de variété si les évaluations sont égales

    for coup in coups_possibles:
        nouveau_plateau = [row[:] for row in plateau_courant]
        nouveau_plateau, piece_capturee = faire_un_coup_func(
            nouveau_plateau, coup['pos_depart'], coup['pos_arrivee']
        )
        
        nouv_nb_deplacements_sans_prise = 0 if piece_capturee else nb_deplacements_sans_prise_glob + 1

        # Appel récursif avec le joueur opposé
        evaluation, _ = minimax_alphabeta(
            nouveau_plateau,
            profondeur - 1,
            alpha,
            beta,
            not joueur_maximise, # Changer de joueur
            nouv_nb_deplacements_sans_prise,
            regle_choisie_id,
            evaluer_position_func,
            verifier_fin_func,
            get_mouvements_bruts_piece_func,
            faire_un_coup_func,
            obtenir_tous_coups_legaux_func,
            args_verifier_fin_func_base, # Les args de base pour verifier_fin_func
            couleur_joueur_maximise,
            couleur_joueur_minimise
        )

        if joueur_maximise:
            if evaluation > max_eval:
                max_eval = evaluation
                meilleur_coup = coup
            alpha = max(alpha, evaluation)
        else: # Joueur minimisant
            if evaluation < min_eval:
                min_eval = evaluation
                meilleur_coup = coup
            beta = min(beta, evaluation)

        if beta <= alpha:
            break # Élague la branche

    return (max_eval if joueur_maximise else min_eval), meilleur_coup


def choisir_meilleur_coup(plateau_actuel, couleur_ia, nb_deplacements_sans_prise_glob,
                          evaluer_position_func, verifier_fin_func,
                          get_mouvements_bruts_piece_func, faire_un_coup_func,
                          args_verifier_fin_func_base, # Args de base pour verifier_fin_func (sans couleur/get_all_moves)
                          regle_choisie_id,
                          obtenir_tous_coups_legaux_func): # Fonction pour obtenir tous les coups légaux
    """
    Fonction principale pour l'IA pour choisir le meilleur coup en utilisant Minimax.
    """
    couleur_adversaire = 'Noir' if couleur_ia == 'Blanc' else 'Blanc'
    
    start_time = time.time()

    meilleure_evaluation, meilleur_coup = minimax_alphabeta(
        plateau_actuel,
        PROFONDEUR_MAX_MINIMAX,
        -float('inf'),
        float('inf'),
        True,  # L'IA est toujours le joueur maximisant
        nb_deplacements_sans_prise_glob,
        regle_choisie_id,
        evaluer_position_func,
        verifier_fin_func,
        get_mouvements_bruts_piece_func,
        faire_un_coup_func,
        obtenir_tous_coups_legaux_func,
        args_verifier_fin_func_base, # Passer les arguments de base pour verifier_fin_func
        couleur_ia,
        couleur_adversaire
    )
    
    end_time = time.time()
    print(f"L'IA a réfléchi pendant {end_time - start_time:.2f} secondes.")
    print(f"Meilleure évaluation trouvée : {meilleure_evaluation}")

    return meilleur_coup
