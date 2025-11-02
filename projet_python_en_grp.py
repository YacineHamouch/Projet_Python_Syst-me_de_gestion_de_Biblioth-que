# On importe les modules dont on a besoin
from typing import Dict, List, Optional, Set, Any
from abc import ABC, abstractmethod  # Pour créer une classe abstraite (classe qui ne peut pas être utilisée directement)
from datetime import datetime, timedelta  # Pour gérer les dates (ajout de timedelta pour le calcul des pénalité)

### CLASSE LIVRE

# Cette classe représente un livre dans la bibliothèque
# Elle contient toutes les infos du livre (titre, auteur, etc.) et gère son état (disponible/emprunté)

class Livre:

    def __init__(self, id_livre: int, titre: str, auteur: str, categorie: str, exemplaires_disponibles: int = 1):
        # Initialisation des attribut
        self.id = id_livre
        self.titre = titre.strip() # strip() enlève les espace avant/après
        self.auteur = auteur.strip()
        self.categorie = categorie.strip()
        self.exemplaires_disponibles = max(0, int(exemplaires_disponibles))  # empêche d’avoir un nombre négatif

    @property
    def statut(self) -> str:
        return "disponible" if self.exemplaires_disponibles > 0 else "emprunté"

    def __repr__(self) -> str:
        return (f"<Livre id={self.id} titre={self.titre!r} auteur={self.auteur!r} "
                f"categorie={self.categorie!r} exemplaires={self.exemplaires_disponibles} statut={self.statut}>")

    def afficher_livre(self) -> str:
        return (f"[{self.id}] {self.titre} — {self.auteur} | Catégorie : {self.categorie} | "
                f"Exemplaires : {self.exemplaires_disponibles} | Statut : {self.statut}")

### CLASSE UTILISATEUR (ABSTRAITE)

# Classe de base pour tous les types d'utilisateurs (Lecteur et Bibliothécaire)
# Elle est abstraite donc on ne peut pas créer un utilisateur directement

class Utilisateur(ABC):
    # Initialisation avec les info de base d'un utilisateur
    def __init__(self, identifiant_unique: int, nom_complet: str, email: str, type_utilisateur: str):
        self.identifiant_unique = identifiant_unique # Chaque utilisateur a un ID unique (adapté en int auto-incrémenté)
        self.nom_complet = nom_complet
        self.email = email
        self.type_utilisateur = type_utilisateur

    # Méthode abstraite que les classes filles doivent implémenter
    @abstractmethod
    def afficher_infos(self):
        pass


### CLASSE LECTEUR 

# Un lecteur peut emprunter et rendre des livre
# C'est une classe qui hérite d'Utilisateur

class Lecteur(Utilisateur):
    # Création d'un nouveau lecteur
    def __init__(self, identifiant_unique: int, nom_complet: str, email: str, bibliotheque):
        super().__init__(identifiant_unique, nom_complet, email, "Lecteur")  # On appelle le constructeur parent
        self.bibliotheque = bibliotheque # Lien vers la bibliothèque pour pouvoir emprunter/rendre

    # Pour emprunter un livre à partir de son ID
    def emprunter_livre(self, id_livre: int): # ID adapté en int
        return self.bibliotheque.effectuer_emprunt(self.identifiant_unique, id_livre)

    # Pour rendre un livre emprunté
    def rendre_livre(self, id_livre: int): # ID adapté en entier
        return self.bibliotheque.effectuer_retour(self.identifiant_unique, id_livre)

    # Affiche les information du lecteur
    def afficher_infos(self):
        print(f"[Lecteur] {self.nom_complet} ({self.email}) - ID: {self.identifiant_unique}")


### CLASSE BIBLIOTHÉCAIRE 

# Un bibliothécaire peut gérer les livres (ajouter, modifier, supprimer)
# C'est aussi une classe qui hérite d'Utilisateur

class Bibliothecaire(Utilisateur):
    def __init__(self, identifiant_unique: int, nom_complet: str, email: str, bibliotheque):
        super().__init__(identifiant_unique, nom_complet, email, "Bibliothécaire")
        self.bibliotheque = bibliotheque

    # Ajoute un nouveau livre au catalogue
    def ajouter_livre(self, titre: str, auteur: str, categorie: str, exemplaires: int):
        try:
            nouveau_livre = self.bibliotheque.ajouter_livre(titre, auteur, categorie, exemplaires)
            print(f"Livre ajouté : {nouveau_livre.titre} par {nouveau_livre.auteur} (ID: {nouveau_livre.id})")
        except ValueError as e:
            print(f"Erreur d'ajout : {e}")
        except Exception as e:
            print(f"Erreur : {e}")

    # Modifie les infos d'un livre existant
    def modifier_livre(self, id_livre: int, titre: Optional[str] = None, auteur: Optional[str] = None, categorie: Optional[str] = None, exemplaires_disponibles: Optional[int] = None):
        try:
            livre_modifie = self.bibliotheque.modifier_livre(
                id_livre, titre=titre, auteur=auteur, categorie=categorie, exemplaires_disponibles=exemplaires_disponibles
            )
            print(f"Livre modifié : {livre_modifie.titre} (ID: {id_livre})")
        except (KeyError, ValueError) as e:
            print(f"Erreur de modification : {e}")

    # Supprime un livre du catalogue
    def supprimer_livre(self, id_livre: int):
        if id_livre in self.bibliotheque._livres:
            try:
                self.bibliotheque.supprimer_livre(id_livre)
                print("Livre supprimé.")
            except ValueError as e:
                print(f"Erreur de suppression : {e}")
        else:
            print("Livre introuvable.")

    # Affiche les informations du bibliothécaire
    def afficher_infos(self):
        print(f"[Bibliothécaire] {self.nom_complet} ({self.email}) - ID: {self.identifiant_unique}")


### CLASSE BIBLIOTHÈQUE

# C'est la classe principale qui gère tout le système
# Elle contient le catalogue des livres et la liste des utilisateurs

class Bibliotheque:

    def __init__(self):
        self._livres: Dict[int, Livre] = {}   # dictionnaire : id → Livre
        self._prochain_id: int = 1            # compteur auto-incrémenté (pour les livres)
        self.utilisateurs: Dict[int, Utilisateur] = {} # clé = ID utilisateur, valeur = objet Utilisateur
        self._prochain_id_utilisateur: int = 1 # compteur auto-incrémenté (pour les utilisateurs)
        # Structure des emprunts (Mise à jour pour inclure la date)
        # clé = ID lecteur (int), valeur = set de frozenset(dictionnaire)
        self.emprunts: Dict[int, Set[Any]] = {}

    ### Gestion des Livres

    # Méthode interne
    def _trouver_livre_ou_erreur(self, id_livre: int) -> Livre:
        if id_livre not in self._livres:
            raise KeyError(f"Livre introuvable (ID {id_livre}).")
        return self._livres[id_livre]

    def ajouter_livre(self, titre: str, auteur: str, categorie: str, exemplaires_disponibles: int = 1) -> Livre:
        # On vérifie d'abord si le livre n'existe pas déjà (même titre)
        for livre in self._livres.values():
            if livre.titre.lower() == titre.strip().lower():
                raise ValueError(f"Un livre avec le titre '{titre}' existe déjà (ID {livre.id}).")

        # Vérification de base :
        if not titre or not auteur or not categorie:
            raise ValueError("Titre, auteur et catégorie sont obligatoires.")
        if exemplaires_disponibles < 0:
            raise ValueError("Le nombre d'exemplaires doit être supérieur ou égal à 0.")

        # Création du livre
        livre = Livre(self._prochain_id, titre, auteur, categorie, exemplaires_disponibles)
        # Ajout au dictionnaire
        self._livres[livre.id] = livre
        # Incrémentation de l’identifiant pour le prochain livre
        self._prochain_id += 1
        return livre

    def modifier_livre(
        self,
        id_livre: int,
        titre: Optional[str] = None,
        auteur: Optional[str] = None,
        categorie: Optional[str] = None,
        exemplaires_disponibles: Optional[int] = None,
    ) -> Livre:
        livre = self._trouver_livre_ou_erreur(id_livre)

        # Mise à jour des champs non vides
        if titre is not None:
            livre.titre = titre.strip()
        if auteur is not None:
            livre.auteur = auteur.strip()
        if categorie is not None:
            livre.categorie = categorie.strip()
        if exemplaires_disponibles is not None:
            if exemplaires_disponibles < 0:
                raise ValueError("Le nombre d'exemplaires doit être supérieur ou égal à 0.")
            livre.exemplaires_disponibles = int(exemplaires_disponibles)

        return livre

    def supprimer_livre(self, id_livre: int) -> None:
        self._trouver_livre_ou_erreur(id_livre)
        # Vérification des emprunts avant suppression (Mise à jour pour la nouvelle structure d'emprunt)
        for emprunts_lecteur in self.emprunts.values():
            if any(dict(emprunt)['id_livre'] == id_livre for emprunt in emprunts_lecteur):
                raise ValueError(f"Le livre ID {id_livre} est actuellement emprunté et ne peut être supprimé.")

        del self._livres[id_livre]

    def lister_livres(self) -> List[Livre]:
        return sorted(self._livres.values(), key=lambda l: (l.titre.lower(), l.auteur.lower()))

    # Recherche / Filtrage
    def rechercher_livres(
        self,
        titre: Optional[str] = None,
        auteur: Optional[str] = None,
        categorie: Optional[str] = None,
        disponible: Optional[bool] = None,  # True = disponible, False = emprunté, None = tout
    ) -> List[Livre]:
        resultats = self._livres.values()

        if titre:
            t = titre.strip().lower()
            resultats = [l for l in resultats if t in l.titre.lower()]
        if auteur:
            a = auteur.strip().lower()
            resultats = [l for l in resultats if a in l.auteur.lower()]
        if categorie:
            c = categorie.strip().lower()
            resultats = [l for l in resultats if c in l.categorie.lower()]
        if disponible is not None:
            if disponible:
                resultats = [l for l in resultats if l.exemplaires_disponibles > 0]
            else:
                resultats = [l for l in resultats if l.exemplaires_disponibles == 0]

        return sorted(resultats, key=lambda l: (l.titre.lower(), l.auteur.lower()))

    ### Gestion des Utilisateurs 

    def ajouter_utilisateur(self, nom_complet: str, email: str, type_utilisateur: str) -> Utilisateur:
        identifiant = self._prochain_id_utilisateur
        nom_complet = nom_complet.strip()
        email = email.strip()

        if type_utilisateur.lower() == "lecteur":
            utilisateur = Lecteur(identifiant, nom_complet, email, self)
        elif type_utilisateur.lower() == "bibliothecaire":
            utilisateur = Bibliothecaire(identifiant, nom_complet, email, self)
        else:
            raise ValueError("Type d'utilisateur invalide. Doit être 'Lecteur' ou 'Bibliothécaire'.")

        self.utilisateurs[identifiant] = utilisateur
        self._prochain_id_utilisateur += 1
        print(f"Utilisateur ajouté : {utilisateur.nom_complet} ({utilisateur.type_utilisateur}) - ID: {identifiant}")
        return utilisateur

    def _trouver_utilisateur_ou_erreur(self, id_utilisateur: int) -> Utilisateur:
        if id_utilisateur not in self.utilisateurs:
            raise KeyError(f"Utilisateur introuvable (ID {id_utilisateur}).")
        return self.utilisateurs[id_utilisateur]


    ### Emprunts et retours

    def effectuer_emprunt(self, id_lecteur: int, id_livre: int) -> bool:
        """Gère la logique d'emprunt et enregistre la date."""
        lecteur = self._trouver_utilisateur_ou_erreur(id_lecteur)
        if not isinstance(lecteur, Lecteur):
            print("Erreur : Seuls les utilisateurs de type Lecteur peuvent emprunter.")
            return False

        livre = self._trouver_livre_ou_erreur(id_livre)

        # Vérifie si le livre est déjà emprunté par ce lecteur en question
        livres_empruntes_ids = {dict(e)['id_livre'] for e in self.emprunts.get(id_lecteur, set())}
        if id_livre in livres_empruntes_ids:
            print(f"Erreur : Livre '{livre.titre}' (ID {id_livre}) est déjà emprunté par ce lecteur.")
            return False
        if livre.exemplaires_disponibles > 0:  # Un lecteur peut emprunter un livre s’il est disponible.
            livre.exemplaires_disponibles -= 1 # le nombre d’exemplaires disponibles diminue ;
            # Enregistrement de l'emprunt avec la date
            nouvel_emprunt = {
                'id_livre': id_livre,
                'date_emprunt': datetime.now()  # l’application enregistre la date d’emprunt.
            }
            # Utilisation d'un set pour stocker les emprunts
            self.emprunts.setdefault(id_lecteur, set()).add(frozenset(nouvel_emprunt.items()))
            print(f"{lecteur.nom_complet} a emprunté le livre : {livre.titre}. Date: {nouvel_emprunt['date_emprunt'].strftime('%Y-%m-%d %H:%M')}")
            return True
        else:
            print(f"Erreur : Livre '{livre.titre}' non disponible (ID {id_livre}).")
            return False

    # Gere les retours de livre 
    def effectuer_retour(self, id_lecteur: int, id_livre: int) -> bool:
        """Gère la logique de retour et vérifie la pénalité"""
        lecteur = self._trouver_utilisateur_ou_erreur(id_lecteur)
        if not isinstance(lecteur, Lecteur):
            print("Erreur : Seuls les utilisateurs de type Lecteur peuvent rendre un livre.")
            return False
        livre = self._trouver_livre_ou_erreur(id_livre)
        emprunt_a_supprimer = None
        date_emprunt = None
        emprunts_lecteur = self.emprunts.get(id_lecteur, set())
        
        # Trouver l'objet emprunt (incluant la date) dans le set
        for emprunt_fs in emprunts_lecteur:
            emprunt = dict(emprunt_fs)
            if emprunt.get('id_livre') == id_livre:
                emprunt_a_supprimer = emprunt_fs
                date_emprunt = emprunt.get('date_emprunt')
                break
        if emprunt_a_supprimer:
            duree_emprunt = datetime.now() - date_emprunt
  
            # Système de pénalité : afficher un message si un livre est gardé plus de 14 jours.
            if duree_emprunt > timedelta(days=14):
                jours_retard = duree_emprunt.days - 14
                print(f"\nATTENTION: {lecteur.nom_complet} rend le livre '{livre.titre}' avec {jours_retard} jour(s) de retard (limite: 14 jours).")

            livre.exemplaires_disponibles += 1  # le nombre d’exemplaires disponibles augmente ;
            emprunts_lecteur.remove(emprunt_a_supprimer)

            # Nettoyer l'entrée si le lecteur n'a plus d'emprunts
            if not emprunts_lecteur:
                 del self.emprunts[id_lecteur]

            print(f"{lecteur.nom_complet} a rendu le livre : {livre.titre}. Durée d'emprunt: {duree_emprunt.days} jours.")
            return True
        else:
            print(f"Erreur : Le livre ID {id_livre} n'est pas enregistré comme emprunté par ce lecteur.")
            return False

    def afficher_emprunts(self, id_utilisateur: Optional[int] = None):
        """Affiche les emprunts (d'un utilisateur ou de tous), incluant la date et le statut de pénalité."""
        if id_utilisateur:  # Si on veut voir les emprunts d'un utilisateur spécifique
            lecteur = self._trouver_utilisateur_ou_erreur(id_utilisateur)
            if not isinstance(lecteur, Lecteur):
                print(f"Erreur : L'utilisateur ID {id_utilisateur} n'est pas un Lecteur.")
                return

            emprunts_lecteur = self.emprunts.get(id_utilisateur, set())
            if emprunts_lecteur:
                print(f"\nLivres empruntés par {lecteur.nom_complet} :")
                for emprunt_fs in emprunts_lecteur:
                    emprunt = dict(emprunt_fs)
                    id_livre = emprunt['id_livre']
                    date_emprunt = emprunt['date_emprunt']
                    livre = self._livres.get(id_livre)
                    
                    if livre:
                        date_str = date_emprunt.strftime('%Y-%m-%d')
                        duree = (datetime.now() - date_emprunt).days
                        statut_retard = f" (RETARD: {duree - 14}j!)" if duree > 14 else ""
                        print(f" - [{id_livre}] {livre.titre} | Emprunté le: {date_str} ({duree} jours){statut_retard}")
                    else:
                        print(f" - Livre ID {id_livre} Introuvable/Supprimé")
            else:
                print(f"\nAucun emprunt en cours pour {lecteur.nom_complet}.")
        else:  # Si on veut voir tous les emprunts
            if not self.emprunts:
                print("\nAucun emprunt enregistré.")
                return
            print("\nTous les emprunts :")
            for user_id, emprunts_lecteur in self.emprunts.items():
                utilisateur = self.utilisateurs.get(user_id)
                nom = utilisateur.nom_complet if utilisateur else f"ID Inconnu ({user_id})"
                print(f"-> {nom} :")
                for emprunt_fs in emprunts_lecteur:
                    emprunt = dict(emprunt_fs)
                    id_livre = emprunt['id_livre']
                    date_emprunt = emprunt['date_emprunt']
                    livre = self._livres.get(id_livre)

                    if livre:
                        date_str = date_emprunt.strftime('%Y-%m-%d')
                        duree = (datetime.now() - date_emprunt).days
                        statut_retard = f" (RETARD: {duree - 14}j!)" if duree > 14 else ""
                        print(f"  - [{id_livre}] {livre.titre} par {livre.auteur} | Date: {date_str}{statut_retard}")
                    else:
                        print(f"  - Livre ID {id_livre} Introuvable/Supprimé")
                        
##############    KHALED !!!!!
    #Tri et filtrage avancé
    def filtrer_livres(self):
        """
        Filtre/Trie les livres selon un critère choisi par l’utilisateur.
        """
        print("\nTri et filtrage des livres")
        print("1. Par titre")
        print("2. Par auteur")
        print("3. Par catégorie")
        print("4. Par disponibilité")
        choix = input("Votre choix : ").strip()

        # Récupère la collection de livres (objets Livre)
        livres_collection = list(self._livres.values())

        if choix == "1":
            livres_tries = sorted(livres_collection, key=lambda livre: livre.titre.lower())
        elif choix == "2":
            livres_tries = sorted(livres_collection, key=lambda livre: livre.auteur.lower())
        elif choix == "3":
            livres_tries = sorted(livres_collection, key=lambda livre: livre.categorie.lower())
        elif choix == "4":
            # disponible first (True > False) : on trie par exemplaires_disponibles > 0
            livres_tries = sorted(livres_collection, key=lambda livre: livre.exemplaires_disponibles > 0, reverse=True)
        else:
            print("Choix invalide.")
            return

        print("\nListe triée :")
        if not livres_tries:
            print("(Aucun livre enregistré)")
            return
        for livre in livres_tries:
            print(" •", livre.afficher_livre())
            
    #Statistiques        
    def afficher_statistiques(self):
        """
        Affiche des statistiques générales sur la bibliothèque :
        - nombre total de titres (livres dans le catalogue)
        - nombre total de lecteurs
        - nombre total d'emprunts en cours
        """
        total_livres = len(self._livres)  # dictionnaire id -> Livre
        total_lecteurs = len([u for u in self.utilisateurs.values() if isinstance(u, Lecteur)])
        total_emprunts = sum(len(emprunts_set) for emprunts_set in self.emprunts.values())

        print("\n=== Statistiques de la bibliothèque ===")
        print(f"Nombre total de titres (livres) : {total_livres}")
        print(f"Nombre total de lecteurs : {total_lecteurs}")
        print(f"Nombre total d'emprunts en cours : {total_emprunts}")

    
    #Système de pénalité    
    def verifier_penalites(self):
        """
        Parcourt self.emprunts (dict id_lecteur -> set of frozenset pairs),
        reconstruit le dict d'emprunt, récupère la date et calcule le délai.
        Affiche le lecteur et le titre pour les retards > 14 jours.
        """
        print("\nVérification des pénalités")
        if not self.emprunts:
            print("Aucun emprunt enregistré.")
            return

        for id_lecteur, emprunts_set in self.emprunts.items():
            lecteur = self.utilisateurs.get(id_lecteur)
            for emprunt_fs in emprunts_set:
                emprunt = dict(emprunt_fs)  # retransforme en dict
                id_livre = emprunt.get('id_livre')
                date_emprunt = emprunt.get('date_emprunt')
                if id_livre is None or date_emprunt is None:
                    continue
                livre = self._livres.get(id_livre)
                duree = (datetime.now() - date_emprunt).days
                if duree > 14:
                    jours_retard = duree - 14
                    if lecteur:
                        print(f"️ Le livre '{livre.titre if livre else id_livre}' emprunté par "
                              f"{lecteur.nom_complet} (ID {lecteur.identifiant_unique}) est en retard de {jours_retard} jour(s).")
                    else:
                        print(f"️ Le livre '{livre.titre if livre else id_livre}' emprunté par ID {id_lecteur} est en retard de {jours_retard} jour(s).")


### Menu de Test 

def menu_bibliotheque():
    biblio = Bibliotheque()

    # Donnees de tests
    bibliothecaire = biblio.ajouter_utilisateur("Yacine Hamouch", "y.hamouch@biblio.fr", "Bibliothecaire")
    lecteur1 = biblio.ajouter_utilisateur("Nassim Nadifi", "n.nadifi@mail.com", "Lecteur")
    print("-" * 30)
    bibliothecaire.ajouter_livre("Harry Potter et la coupe de feu", "J.K. Rowling", "Fantasy", 2)
    bibliothecaire.ajouter_livre("Python pour les nuls", "Stephen Lott", "Informatique", 1)
    print("-" * 30)

    while True:
        print("\nSystème de Gestion de Bibliothèque Numérique")
        print("1. Gérer les livres (Ajout/Modif/Suppr/Liste/Recherche)")
        print("2. Gérer les utilisateurs (Ajout/Liste)")
        print("3. Gérer les emprunts (Emprunter/Rendre/Afficher)")
        print("4. Tri / Filtrage des livres")
        print("5. Statistiques globales")
        print("6. Vérifier les pénalités")
        print("0. Quitter")
        choix = input("Votre choix : ").strip()

        try:
            if choix == "1":
                menu_livres_complet(biblio, bibliothecaire)

            elif choix == "2":
                print("\nGestion des Utilisateurs")
                print("1. Ajouter un utilisateur")
                print("2. Afficher tous les utilisateurs")
                choix_user = input("Votre choix : ").strip()

                if choix_user == "1":
                    nom = input("Nom complet : ")
                    email = input("Email : ")
                    type_u = input("Type (Lecteur/Bibliothecaire) : ")
                    biblio.ajouter_utilisateur(nom, email, type_u)
                elif choix_user == "2":
                    print("\nListe des utilisateurs :")
                    for user in biblio.utilisateurs.values():
                        user.afficher_infos()
                else:
                    print("Choix invalide.")

            elif choix == "3":
                print("\nGestion des Emprunts")
                print("1. Emprunter un livre")
                print("2. Rendre un livre")
                print("3. Afficher les emprunts (tous ou par lecteur)")
                choix_emprunt = input("Votre choix : ").strip()

                if choix_emprunt == "1":
                    id_lecteur = int(input("ID du Lecteur : "))
                    id_livre = int(input("ID du Livre à emprunter : "))
                    lecteur_a_emprunter = biblio._trouver_utilisateur_ou_erreur(id_lecteur)
                    if isinstance(lecteur_a_emprunter, Lecteur):
                        lecteur_a_emprunter.emprunter_livre(id_livre)
                    else:
                        print("Erreur : ID utilisateur invalide ou n'est pas un Lecteur.")

                elif choix_emprunt == "2":
                    id_lecteur = int(input("ID du Lecteur : "))
                    id_livre = int(input("ID du Livre à rendre : "))
                    lecteur_a_rendre = biblio._trouver_utilisateur_ou_erreur(id_lecteur)
                    if isinstance(lecteur_a_rendre, Lecteur):
                        lecteur_a_rendre.rendre_livre(id_livre)
                    else:
                        print("Erreur : ID utilisateur invalide ou n'est pas un Lecteur.")

                elif choix_emprunt == "3":
                    id_u = input("ID du Lecteur (laisser vide pour tous) : ").strip()
                    biblio.afficher_emprunts(int(id_u) if id_u else None)

                else:
                    print("Choix invalide.")
                    
            elif choix == "4":
                # Tri / filtrage
                biblio.filtrer_livres()
                
            elif choix == "5":
                biblio.afficher_statistiques()
                
            elif choix == "6":
                biblio.verifier_penalites()

            elif choix == "0":
                print("Au revoir !")
                break

            else:
                print("Choix invalide, réessayez.")

        except (ValueError, KeyError, TypeError) as e:
            print("Erreur :", e)


def menu_livres_complet(biblio: Bibliotheque, bibliothecaire: Bibliothecaire):
    """Menu pour les opérations du bibliothécaire sur les livres."""
    print("-" * 30)
    print("Accès en tant que Bibliothécaire pour la gestion des Livres")
    while True:
        print("\nGestion des livres")
        print("1. Ajouter un livre")
        print("2. Modifier un livre")
        print("3. Supprimer un livre")
        print("4. Lister les livres")
        print("5. Rechercher un livre")
        print("0. Retour au menu principal")
        choix = input("Votre choix : ").strip()

        try:
            if choix == "1":
                # Ajout d’un livre
                titre = input("Titre : ")
                auteur = input("Auteur : ")
                categorie = input("Catégorie : ")
                exemplaires = int(input("Nombre d'exemplaires : "))
                bibliothecaire.ajouter_livre(titre, auteur, categorie, exemplaires)

            elif choix == "2":
                # Modification d’un livre
                id_livre = int(input("ID du livre à modifier : "))
                print("(Laisser vide pour ne pas modifier un champ)")
                nv_titre = input("Nouveau titre : ").strip() or None
                nv_auteur = input("Nouvel auteur : ").strip() or None
                nv_categorie = input("Nouvelle catégorie : ").strip() or None
                nv_exemplaires = input("Nouveau nombre d'exemplaires : ").strip()
                nv_exemplaires = int(nv_exemplaires) if nv_exemplaires else None

                bibliothecaire.modifier_livre(
                    id_livre,
                    titre=nv_titre,
                    auteur=nv_auteur,
                    categorie=nv_categorie,
                    exemplaires_disponibles=nv_exemplaires,
                )

            elif choix == "3":
                # Suppression d’un livre
                id_livre = int(input("ID du livre à supprimer : "))
                bibliothecaire.supprimer_livre(id_livre)

            elif choix == "4":
                # Liste de tous les livres
                livres = biblio.lister_livres()
                if not livres:
                    print("(Aucun livre enregistré)")
                else:
                    print("\nListe complète des livres")
                    for livre in livres:
                        print(" •", livre.afficher_livre())

            elif choix == "5":
                # Recherche
                titre = input("Titre (laisser vide pour ignorer) : ").strip() or None
                auteur = input("Auteur (laisser vide pour ignorer) : ").strip() or None
                categorie = input("Catégorie (laisser vide pour ignorer) : ").strip() or None
                dispo = input("Disponible ? (o/n/vide=ignorer) : ").strip().lower()
                if dispo == "o":
                    disponible = True
                elif dispo == "n":
                    disponible = False
                else:
                    disponible = None

                resultats = biblio.rechercher_livres(titre, auteur, categorie, disponible)
                if not resultats:
                    print("(Aucun livre trouvé)")
                else:
                    print("\nRésultats de la recherche")
                    for livre in resultats:
                        print(" •", livre.afficher_livre())

            elif choix == "0":
                print("Retour au menu principal.")
                break

            else:
                print("Choix invalide, réessayez.")

        except (ValueError, KeyError) as e:
            print("Erreur :", e)


# Lancement du programme

if __name__ == "__main__":
    menu_bibliotheque()