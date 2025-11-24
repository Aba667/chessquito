# Fichier : main.py (ou chessquito2.py)

import random
import time
import plateau
import pieces
import regles_jeu
import ia_player

# Constantes pour les règles du jeu (à ajuster si vos noms de fonction diffèrent dans regles_jeu.py)
REGLES_DU_JEU = {
    1: {
        'nom_regle': 'Toutes pièces capturées ou 5 coups sans prise',
        'pieces_initiales': ['Tour', 'Fou', 'Cavalier', 'Reine'],
        'evaluer_position': regles_jeu.evaluer_position_regle_1_et_2,
        'verifier_fin': regles_jeu.verifier_fin_partie_regle_1_et_2,
        'args_verifier_fin': [], # Pas d'arguments supplémentaires nécessaires ici
    },
    2: {
        'nom_regle': 'Toutes pièces capturées ou 5 coups sans prise',
        'pieces_initiales': ['Tour', 'Fou', 'Cavalier', 'Reine-Pion'],
        'evaluer_position': regles_jeu.evaluer_position_regle_1_et_2, # Peut réutiliser la même évaluation de base
        'verifier_fin': regles_jeu.verifier_fin_partie_regle_1_et_2,
        'args_verifier_fin': [], # Pas d'arguments supplémentaires nécessaires ici
    },
    3: {
        'nom_regle': 'Reine-Roi échec et mat, pat ou 5 coups sans prise',
        'pieces_initiales': ['Tour', 'Fou', 'Cavalier', 'Reine-Roi'],
        'evaluer_position': regles_jeu.evaluer_position_regle_3,
        'verifier_fin': regles_jeu.verifier_fin_partie_regle_3,
        # IMPORTANT : Ne passer que get_mouvements_bruts_piece_func et faire_un_coup_func ici.
        # obtenir_tous_coups_legaux_func et la couleur seront passés via ia_player à minimax.
        'args_verifier_fin': [pieces.get_tous_mouvements_piece, plateau.faire_un_coup],
    }
}


# --- Classe pour gérer un joueur ---
class Joueur:
    def __init__(self, couleur, est_ia, regle_choisie_id, est_humain=False):
        self.couleur = couleur
        self.est_ia = est_ia
        self.est_humain = est_humain
        self.pieces_a_placer = list(REGLES_DU_JEU[regle_choisie_id]['pieces_initiales'])
        
        # Pour la règle 3, on s'assure que 'Reine-Roi' est la première pièce à placer.
        # Pour les autres règles, l'ordre n'est pas imposé et le joueur humain pourra choisir.
        self.roi_reine_roi_place_pour_regle_3 = False # Nouveau drapeau pour suivre le placement du Reine-Roi
        if regle_choisie_id == 3 and 'Reine-Roi' in self.pieces_a_placer:
            # On ne retire pas et insère pas ici. On le gérera dans choisir_piece_et_placement.
            pass # La liste reste dans son ordre initial, on gérera le premier tour spécifiquement.

    def placement_met_en_echec_le_roi(self, piece, couleur, position, plateau_courant):
        plateau_simule = [row[:] for row in plateau_courant]
        r, c = position
        plateau_simule[r][c] = {"type": piece, "couleur": couleur}
        return regles_jeu.est_roi_en_echec(plateau_simule, 'Blanc' if couleur == 'Noir' else 'Noir', pieces.get_tous_mouvements_piece)

    def choisir_piece_et_placement(self, current_plateau, regle_choisie_id):
        pieces_restantes = self.pieces_a_placer

        if not pieces_restantes:
            print(f"DEBUG: {self.couleur} n'a plus de pièces à placer.")
            return None, None

        if self.est_ia: # Logique IA reste inchangée
            type_piece_a_placer_base = pieces_restantes[0]
            type_piece_reel_pour_plateau = type_piece_a_placer_base # Pas de conversion spéciale pour l'instant

            if regle_choisie_id == 3 and not self.roi_reine_roi_place_pour_regle_3:
                # Premier placement pour la Règle 3 : doit être Reine-Roi
                if 'Reine-Roi' in pieces_restantes:
                    type_piece_a_placer_base = 'Reine-Roi'
                    type_piece_reel_pour_plateau = 'Reine-Roi'
                    print(f"Vous devez placer votre Reine-Roi.")

            print(f"{self.couleur} IA place son/sa {type_piece_reel_pour_plateau} (type de base: {type_piece_a_placer_base})")
            type_piece_choisie_pour_placement, pos_a_placer = ia_player.choisir_placement_initial(
                current_plateau, self.couleur, type_piece_reel_pour_plateau
            )
            if type_piece_choisie_pour_placement:
                self.pieces_a_placer.remove(type_piece_a_placer_base)
                return type_piece_choisie_pour_placement, pos_a_placer
            else:
                print(f"DEBUG: L'IA {self.couleur} n'a trouvé aucun emplacement valide.")
                return None, None

        elif self.est_humain:
            print(f"\n--- C'est au tour de {self.couleur} (humain) de placer une pièce ---")
            
            type_piece_a_placer_base = None
            pos_a_placer = None

            if regle_choisie_id == 3 and not self.roi_reine_roi_place_pour_regle_3:
                # Premier placement pour la Règle 3 : doit être Reine-Roi
                if 'Reine-Roi' in pieces_restantes:
                    type_piece_a_placer_base = 'Reine-Roi'
                    type_piece_reel_pour_plateau = 'Reine-Roi'
                    print(f"Vous devez placer votre Reine-Roi.")
                else:
                    print("Erreur: Reine-Roi introuvable dans les pièces à placer pour la Règle 3. Fin de la partie.")
                    return None, None # Situation anormale, le jeu devrait s'arrêter

                while True:
                    try:
                        coords_str = input("Entrez les coordonnées de placement pour votre Reine-Roi (ex: A1, B3) : ").upper()
                        r, c = plateau.coords_vers_indices(coords_str[0], int(coords_str[1]))
                        if 0 <= r < plateau.TAILLE_PLATEAU and 0 <= c < plateau.TAILLE_PLATEAU and current_plateau[r][c] is None:
                            pos_a_placer = (r, c)

                            if self.placement_met_en_echec_le_roi(type_piece_reel_pour_plateau, self.couleur, pos_a_placer, current_plateau):
                                print("Ce placement met le roi adverse en échec. Choisissez une autre position.")
                                continue

                            self.pieces_a_placer.remove(type_piece_a_placer_base)
                            self.roi_reine_roi_place_pour_regle_3 = True # Marquer comme placé
                            print(f"{self.couleur} (Humain) place son/sa {type_piece_reel_pour_plateau} en {coords_str}")
                            return type_piece_reel_pour_plateau, pos_a_placer
                        else:
                            print("Position invalide ou occupée. Réessayez.")
                    except (ValueError, IndexError):
                        print("Format de coordonnées invalide. Utilisez A1, B2, etc.")
            else:
                # Pour les règles 1, 2 ou après le placement du Reine-Roi pour la règle 3
                print(f"Pièces restantes à placer : {', '.join(pieces_restantes)}")
                while True:
                    piece_choisie_str = input("Entrez le type de pièce à placer (ex: Tour, Fou) : ").strip()
                    piece_choisie_str = '-'.join(mot.capitalize() for mot in piece_choisie_str.split('-'))
                    
                    # Normalisation pour Reine-Roi si l'utilisateur entre "reine roi"
                    if "reine" in piece_choisie_str.lower() and "roi" in piece_choisie_str.lower():
                        piece_choisie_str = "Reine-Roi"
                    
                    if piece_choisie_str not in pieces_restantes:
                        print(f"'{piece_choisie_str}' n'est pas une pièce valide ou n'est plus disponible. Réessayez.")
                        continue
                    
                    type_piece_a_placer_base = piece_choisie_str
                    type_piece_reel_pour_plateau = type_piece_a_placer_base # Pas de conversion spéciale pour l'instant

                    try:
                        coords_str = input(f"Entrez les coordonnées de placement pour votre {type_piece_reel_pour_plateau} (ex: A1, B3) : ").upper()
                        r, c = plateau.coords_vers_indices(coords_str[0], int(coords_str[1]))
                        if 0 <= r < plateau.TAILLE_PLATEAU and 0 <= c < plateau.TAILLE_PLATEAU and current_plateau[r][c] is None:
                            pos_a_placer = (r, c)

                            if self.placement_met_en_echec_le_roi(type_piece_reel_pour_plateau, self.couleur, pos_a_placer, current_plateau):
                                print("Ce placement met le roi adverse en échec. Choisissez une autre position.")
                                continue

                            self.pieces_a_placer.remove(type_piece_a_placer_base)
                            print(f"{self.couleur} (Humain) place son/sa {type_piece_reel_pour_plateau} en {coords_str}")
                            return type_piece_reel_pour_plateau, pos_a_placer
                        else:
                            print("Position invalide ou occupée. Réessayez.")
                    except (ValueError, IndexError):
                        print("Format de coordonnées invalide. Utilisez A1, B2, etc.")

        else: # Adversaire simulé (logique inchangée, il prend la première pièce de sa liste)
            print(f"C'est au tour de {self.couleur} (adversaire simulé) de placer une pièce.")
            
            # L'adversaire simulé prend la première pièce de sa liste
            type_piece_a_placer_base = pieces_restantes[0]
            type_piece_reel_pour_plateau = type_piece_a_placer_base 

            # Si c'est la Règle 3 et que le Reine-Roi n'a pas été placé pour l'adversaire simulé
            if regle_choisie_id == 3 and not self.roi_reine_roi_place_pour_regle_3:
                if 'Reine-Roi' in pieces_restantes:
                    type_piece_a_placer_base = 'Reine-Roi'
                    type_piece_reel_pour_plateau = 'Reine-Roi'
                # Else: (S'il n'y a pas de Reine-Roi dans la liste, on continue avec la première pièce)
                
            cases_vides = []
            for r in range(plateau.TAILLE_PLATEAU):
                for c in range(plateau.TAILLE_PLATEAU):
                    if current_plateau[r][c] is None:
                        cases_vides.append((r, c))
            
            if cases_vides:
                # Pour le simulé, s'il doit placer la Reine-Roi pour la Règle 3, 
                # il pourrait préférer un placement central ou sécurisé.
                # Pour l'instant, on laisse aléatoire pour la simplicité, mais l'IA serait meilleure.
                pos_a_placer = random.choice(cases_vides)
                
                self.pieces_a_placer.remove(type_piece_a_placer_base)
                # Marquer comme placé si c'était le Reine-Roi pour la Règle 3
                if type_piece_a_placer_base == 'Reine-Roi' and regle_choisie_id == 3:
                    self.roi_reine_roi_place_pour_regle_3 = True

                print(f"{self.couleur} (Simulé) place son/sa {type_piece_reel_pour_plateau} en {plateau.indices_vers_coords(pos_a_placer[0], pos_a_placer[1])}")
                return type_piece_reel_pour_plateau, pos_a_placer
            else:
                print(f"DEBUG: L'adversaire simulé {self.couleur} n'a trouvé aucun emplacement valide.")
                return None, None


    def jouer_un_coup(self, current_plateau, regle_choisie_id, nb_deplacements_sans_prise_glob):
        evaluer_position_func = REGLES_DU_JEU[regle_choisie_id]['evaluer_position']
        verifier_fin_func = REGLES_DU_JEU[regle_choisie_id]['verifier_fin']
        
        # Préparer les arguments de base pour les fonctions comme verifier_fin_func ou obtenir_tous_coups_legaux
        # Ces arguments viennent de REGLES_DU_JEU, qui ne contient que get_mouvements_bruts_piece_func et faire_un_coup_func pour Règle 3
        args_verifier_fin_base_from_rules = list(REGLES_DU_JEU[regle_choisie_id]['args_verifier_fin'])

        if self.est_ia:
            print(f"L'IA {self.couleur} est en train de réfléchir...")
            # *** C'EST ICI QUE LA CORRECTION PRINCIPALE EST FAITE ***
            meilleur_coup = ia_player.choisir_meilleur_coup(
                current_plateau,
                self.couleur,
                nb_deplacements_sans_prise_glob,
                evaluer_position_func,
                verifier_fin_func,
                pieces.get_tous_mouvements_piece, # <- get_mouvements_bruts_piece_func
                plateau.faire_un_coup,
                args_verifier_fin_base_from_rules, # Base args pour verifier_fin_func (sans la couleur et obtenir_tous_coups_legaux)
                regle_choisie_id,
                ia_player.obtenir_tous_coups_legaux # <- obtenir_tous_coups_legaux_func, explicitement passé
            )
            # ******************************************************

            if meilleur_coup:
                print(f"L'IA {self.couleur} joue de {plateau.indices_vers_coords(meilleur_coup['pos_depart'][0], meilleur_coup['pos_depart'][1])} "
                      f"vers {plateau.indices_vers_coords(meilleur_coup['pos_arrivee'][0], meilleur_coup['pos_arrivee'][1])} "
                      f"({meilleur_coup['piece_type']}).")
                return meilleur_coup['pos_depart'], meilleur_coup['pos_arrivee']
            else:
                print(f"L'IA {self.couleur} n'a pas trouvé de coup ! (Partie bloquée ou bug ?)")
                return None, None
        elif self.est_humain: # BLOC PLUS EXPLICITE POUR LE JOUEUR HUMAIN
            print(f"\n--- C'est au tour de {self.couleur} (humain) de jouer ---")
            
            # Préparer les arguments pour obtenir_tous_coups_legaux pour le joueur humain
            # incluant la couleur du joueur actuel pour la Règle 3
            # L'obtention des coups légaux pour l'humain doit ressembler à celle de l'IA pour la règle 3
            
            # On construit args_verifier_fin_for_human_check pour qu'elle corresponde à la signature
            # que obtnir_tous_coups_legaux s'attend pour appeler verifier_fin_func.
            # get_mouvements_bruts_piece_func, faire_un_coup_func, verifier_fin_func, args_verifier_fin_func_base
            # NOTE : On passe bien les arguments attendus par obtenir_tous_coups_legaux.
            
            # Pour la Règle 3, la verifier_fin_func appellée par obtenir_tous_coups_legaux aura besoin
            # de (plateau, nb_deplacements_sans_prise_glob, get_mouvements_bruts_piece_func, faire_un_coup_func, obtenir_tous_coups_legaux_func, couleur_du_joueur_qui_doit_jouer)
            # Donc on doit passer args_verifier_fin_base_from_rules à obtenir_tous_coups_legaux.
            
            while True:
                try:
                    # Étape 1: Demander la position de la pièce à déplacer
                    pos_depart_str = input("Entrez les coordonnées de la pièce à déplacer (ex: A1, B3) : ").upper()
                    r_dep, c_dep = plateau.coords_vers_indices(pos_depart_str[0], int(pos_depart_str[1]))

                    # Vérifier si la case de départ est valide et contient une de vos pièces
                    if not (0 <= r_dep < plateau.TAILLE_PLATEAU and 0 <= c_dep < plateau.TAILLE_PLATEAU):
                        print("Coordonnées de départ hors plateau. Réessayez.")
                        continue
                    
                    piece_a_bouger = current_plateau[r_dep][c_dep]
                    if not piece_a_bouger or piece_a_bouger['couleur'] != self.couleur:
                        print(f"La case {pos_depart_str} est vide ou ne contient pas une de vos pièces. Réessayez.")
                        continue

                    # Étape 2: Demander la position d'arrivée
                    pos_arrivee_str = input(f"Entrez les coordonnées de la destination pour {piece_a_bouger['type']} en {pos_depart_str} (ex: C2, D4) : ").upper()
                    r_arr, c_arr = plateau.coords_vers_indices(pos_arrivee_str[0], int(pos_arrivee_str[1]))

                    # Vérifier si la case d'arrivée est valide
                    if not (0 <= r_arr < plateau.TAILLE_PLATEAU and 0 <= c_arr < plateau.TAILLE_PLATEAU):
                        print("Coordonnées d'arrivée hors plateau. Réessayez.")
                        continue

                    # Étape 3: Vérifier si le coup est légal en utilisant la logique de l'IA (obtenir_tous_coups_legaux)
                    # NOTE : obtenir_tous_coups_legaux sera appelé par le joueur humain pour validation.
                    # Il faut donc lui passer les mêmes dépendances que l'IA.
                    tous_coups_legaux = ia_player.obtenir_tous_coups_legaux(
                        current_plateau,
                        self.couleur,
                        regle_choisie_id,
                        pieces.get_tous_mouvements_piece,
                        plateau.faire_un_coup,
                        verifier_fin_func,
                        args_verifier_fin_base_from_rules # Base args pour verifier_fin_func
                    )
                    
                    coup_valide_trouve = False
                    for coup_legal in tous_coups_legaux:
                        if coup_legal['pos_depart'] == (r_dep, c_dep) and coup_legal['pos_arrivee'] == (r_arr, c_arr):
                            coup_valide_trouve = True
                            break
                    
                    if coup_valide_trouve:
                        print(f"Vous jouez : {plateau.indices_vers_coords(r_dep, c_dep)} -> {plateau.indices_vers_coords(r_arr, c_arr)} ({piece_a_bouger['type']}).")
                        return (r_dep, c_dep), (r_arr, c_arr)
                    else:
                        print(f"Coup invalide pour {piece_a_bouger['type']} de {pos_depart_str} à {pos_arrivee_str}. Cette pièce ne peut pas se déplacer ainsi ou le coup est illégal (ex: mettrait le roi en échec). Réessayez.")

                except (ValueError, IndexError):
                    print("Format de coordonnées invalide. Utilisez A1, B2, etc. Réessayez.")
        else: # Adversaire simulé
            print(f"C'est au tour de {self.couleur} (adversaire simulé) de jouer.")
            coups_possibles_adversaire = ia_player.obtenir_tous_coups_legaux(
                current_plateau,
                self.couleur,
                regle_choisie_id,
                pieces.get_tous_mouvements_piece,
                plateau.faire_un_coup,
                verifier_fin_func,
                args_verifier_fin_base_from_rules # Base args pour verifier_fin_func
            )
            if coups_possibles_adversaire:
                coup_choisi = random.choice(coups_possibles_adversaire)
                pos_depart, pos_arrivee = coup_choisi['pos_depart'], coup_choisi['pos_arrivee']
                print(f"{self.couleur} (Simulé) joue de {plateau.indices_vers_coords(pos_depart[0], pos_depart[1])} "
                      f"vers {plateau.indices_vers_coords(pos_arrivee[0], pos_arrivee[1])}.")
                return pos_depart, pos_arrivee
            else:
                print(f"L'adversaire {self.couleur} (Simulé) n'a pas de coup légal.")
                return None, None


def jouer_partie(regle_choisie_id, joueur_ia_couleur='Blanc', joueur_humain_couleur=None):
    plateau_jeu = plateau.creer_plateau_vide() # Assurez-vous que cette fonction existe dans plateau.py
    nb_deplacements_sans_prise_glob = 0 # Compteur global pour la règle des 5 coups

    print(f"--- Démarrage d'une partie de Chessquito (Règle {regle_choisie_id}: {REGLES_DU_JEU[regle_choisie_id]['nom_regle']}) ---")
    plateau.afficher_plateau(plateau_jeu)

    # Initialisation des joueurs
    joueur_blanc_est_ia = (joueur_ia_couleur == 'Blanc')
    joueur_noir_est_ia = (joueur_ia_couleur == 'Noir')

    joueur_blanc_est_humain = (joueur_humain_couleur == 'Blanc')
    joueur_noir_est_humain = (joueur_humain_couleur == 'Noir')

    joueur_blanc = Joueur('Blanc', joueur_blanc_est_ia, regle_choisie_id, joueur_blanc_est_humain)
    joueur_noir = Joueur('Noir', joueur_noir_est_ia, regle_choisie_id, joueur_noir_est_humain)

    # Ordre de placement : Blanc puis Noir
    ordre_placement = [joueur_blanc, joueur_noir]
    
    print("\n--- PHASE DE PLACEMENT DES PIÈCES ---")
    for _ in range(len(REGLES_DU_JEU[regle_choisie_id]['pieces_initiales'])): # Chaque joueur place toutes ses pièces
        for joueur_actuel_placement in ordre_placement:
            if not joueur_actuel_placement.pieces_a_placer:
                continue # Ce joueur a déjà placé toutes ses pièces
            
            type_piece_a_placer, pos_a_placer = joueur_actuel_placement.choisir_piece_et_placement(
                plateau_jeu, regle_choisie_id
            )
            
            if type_piece_a_placer is None: # Si aucun placement n'est possible (ex: plus de cases vides)
                print(f"Le joueur {joueur_actuel_placement.couleur} n'a pas pu placer de pièce. Fin du placement.")
                return None, "Fin prématurée du placement"
            
            plateau.placer_piece(plateau_jeu, type_piece_a_placer, joueur_actuel_placement.couleur, pos_a_placer[0], pos_a_placer[1])
            plateau.afficher_plateau(plateau_jeu)
    
    print("\n--- DÉBUT DE LA PHASE DE JEU ---")
    tour = 1
    couleur_du_tour = 'Blanc' # Blanc commence toujours pour les déplacements

    while True:
        print(f"\n--- TOUR {tour} - C'est au tour de {couleur_du_tour} ---")

        if couleur_du_tour == 'Blanc':
            joueur_actuel = joueur_blanc
            joueur_adverse = joueur_noir
        else:
            joueur_actuel = joueur_noir
            joueur_adverse = joueur_blanc

        # Préparation des arguments pour verifier_fin_func
        # Ces arguments sont ceux que verifier_fin_func *reçoit*.
        # Pour Règle 3, verifier_fin_func attend 6 arguments:
        # (plateau, nb_deplacements_sans_prise, get_mouvements_bruts_piece_func, faire_un_coup_func, obtenir_tous_coups_legaux_func, couleur_du_joueur_qui_doit_jouer)
        
        args_for_verifier_fin_call = list(REGLES_DU_JEU[regle_choisie_id]['args_verifier_fin'])
        # args_for_verifier_fin_call contient maintenant [pieces.get_tous_mouvements_piece, plateau.faire_un_coup]
        
        if regle_choisie_id == 3:
            args_for_verifier_fin_call.append(ia_player.obtenir_tous_coups_legaux) # Le 5ème argument
            args_for_verifier_fin_call.append(couleur_du_tour) # Le 6ème argument

        partie_finie_pre_move, gagnant_pre_move, raison_pre_move = REGLES_DU_JEU[regle_choisie_id]['verifier_fin'](
            plateau_jeu, 
            nb_deplacements_sans_prise_glob, 
            *args_for_verifier_fin_call # Dépaquette les 4 arguments supplémentaires si Règle 3
        )
        
        if partie_finie_pre_move:
            print("\n--- FIN DE LA PARTIE ---")
            print(f"Raison : {raison_pre_move}")
            if gagnant_pre_move:
                print(f"Le gagnant est : {gagnant_pre_move}")
            else:
                print("La partie est un match nul.")
            return gagnant_pre_move, raison_pre_move


        pos_depart, pos_arrivee = joueur_actuel.jouer_un_coup(
            plateau_jeu, regle_choisie_id, nb_deplacements_sans_prise_glob
        )
        
        if pos_depart is None or pos_arrivee is None:
            # Cette condition devrait normalement être détectée par verifier_fin_func avant le coup.
            # Si elle se produit ici, c'est que le joueur (IA ou simulé) n'a pas pu trouver de coup,
            # mais que verifier_fin_func n'a pas déclaré la fin de partie (mat/pat).
            # Cela peut arriver si les conditions de fin de partie ne sont pas 100% robustes
            # ou si l'IA/simulé ne trouve pas de coups pour des raisons autres que mat/pat.
            print(f"Le joueur {joueur_actuel.couleur} n'a pas pu effectuer de coup. La partie est probablement un match nul.")
            return None, f"Le joueur {joueur_actuel.couleur} n'a pas pu effectuer de coup."


        plateau_jeu, piece_capturee = plateau.faire_un_coup(plateau_jeu, pos_depart, pos_arrivee)
        plateau.afficher_plateau(plateau_jeu)

        if piece_capturee:
            nb_deplacements_sans_prise_glob = 0
            print(f"-> {piece_capturee['couleur']} {piece_capturee['type']} capturé(e) !")
        else:
            nb_deplacements_sans_prise_glob += 1

        # Vérification de fin de partie après le coup (pour les conditions dépendantes de l'état post-coup)
        # La couleur passée ici est la couleur du joueur qui vient de jouer.
        # Si verifier_fin_func vérifie l'état pour le *prochain* joueur, il faudrait passer l'autre couleur.
        # Ici, elle vérifie l'état global et les conditions de la règle (ex: 5 coups sans prise).
        
        # Pour la règle 3, on re-prépare args_for_verifier_fin_call si la fonction s'attend à la couleur du joueur qui vient de jouer
        # ou si elle a besoin de la couleur du prochain joueur pour un échec et mat / pat immédiat (ce qui est le cas pour le MAT/PAT)
        # On passe la couleur du joueur adverse (le prochain à jouer)
        
        args_for_verifier_fin_post_move_check = list(REGLES_DU_JEU[regle_choisie_id]['args_verifier_fin'])
        if regle_choisie_id == 3:
            args_for_verifier_fin_post_move_check.append(ia_player.obtenir_tous_coups_legaux)
            args_for_verifier_fin_post_move_check.append(joueur_adverse.couleur) # La couleur du PROCHAIN joueur

        partie_finie_post_move, gagnant_post_move, raison_post_move = REGLES_DU_JEU[regle_choisie_id]['verifier_fin'](
            plateau_jeu, 
            nb_deplacements_sans_prise_glob, 
            *args_for_verifier_fin_post_move_check
        )
        
        if partie_finie_post_move:
            print("\n--- FIN DE LA PARTIE ---")
            print(f"Raison : {raison_post_move}")
            if gagnant_post_move:
                print(f"Le gagnant est : {gagnant_post_move}")
            else:
                print("La partie est un match nul.")
            return gagnant_post_move, raison_post_move

        # Changement de joueur pour le prochain tour
        couleur_du_tour = 'Noir' if couleur_du_tour == 'Blanc' else 'Blanc'
        tour += 1

if __name__ == "__main__":
    regle_a_jouer = int(input("Quelle règle faut-il jouer ? "))

    ia_commence = input("Est-ce que l'IA commence ? (O/N) ").strip().capitalize() == 'O'

    ma_couleur_ia =  'Blanc' if ia_commence else 'Noir'
    ma_couleur_humaine = 'None' if ia_commence else 'Blanc'

    jouer_partie(regle_a_jouer, ma_couleur_ia, ma_couleur_humaine)

