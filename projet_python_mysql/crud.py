from db import get_connection
from datetime import date


#  Récupérer la connexion et le curseur 
conn, cursor = get_connection()
if conn is None or cursor is None:
    exit() 
#  cursor permet de communiquer avec la base 
# fonction pour controler le saisie sur le nom
def saisir_nom_prenom(colone):
    while True:
        valeur = input(f"{colone} : ").strip()
        if valeur.isalpha():
            return valeur.capitalize()
        else:
            print(f"Erreur : {colone} doit contenir uniquement des lettres.")

# fonction pour la promotion

def saisir_promo():
    while True:
        promo = input("Promo (ex: P4) : ").strip()
        if len(promo) == 2 and promo[0].isalpha() and promo[1].isdigit():
            return promo.upper()
        else:
            print("la promo doit commencer par une lettre suivie d’un chiffre (ex: P4).")

# fonction sur les id quand user donner Id pour chercher un apprennt
def saisir_id():
    while True:
        try:
            id_val = int(input("ID de l'apprenant : "))
            if id_val > 0:
                return id_val
            else:
                print("L'ID doit être un entier positif.")
        except ValueError:
            print("veuillez entrer un entier valide.")


def ajouter_apprenant():
    nom = saisir_nom_prenom("Nom")
    prenom = saisir_nom_prenom("Prénom")
    promo = saisir_promo()
    
    try:
        #  permet de garder en memoire les resultats existe
        cursor.execute("INSERT INTO apprenants (nom, prenom, promo) VALUES (%s, %s, %s)", (nom, prenom, promo))
        conn.commit()
        print(f"{nom} {prenom} {promo} ajouté avec succès !")
    except mysql.connector.Error as err:
        print(f"Erreur lors de l'ajout : {err}")

# fonction afficher apprenants presents
def afficher_presents():
    today = date.today()
    cursor.execute("""
    SELECT a.id, a.nom, a.prenom, a.promo
    FROM presence p
    JOIN apprenants a ON p.id_apprenant = a.id
    WHERE p.date=%s AND p.statut='présent'
    """, (today,))
    presents = cursor.fetchall()
    if presents:
        print("Apprenants présents aujourd'hui :")
        for id_, nom, prenom, promo in presents:
            print(f"ID: {id_} | {nom} --{prenom} --({promo})")
    else:
        print("Aucun apprenant présent aujourd'hui.")

# fonction enregistrer presences
def enregistrer_presence():
    today = date.today()
    afficher_presents()
    while True:
        print("Tapez 0 pour revenir au menu.")
        id_apprenant = saisir_id()  # Utilisation de la fonction
        if id_apprenant == 0:
            break

        cursor.execute("SELECT nom, prenom FROM apprenants WHERE id=%s", (id_apprenant,))
        apprenant = cursor.fetchone()
        if not apprenant:
            print(f"Aucun apprenant trouvé avec l'ID {id_apprenant}.")
            continue

        nom, prenom = apprenant

        # Vérifie si déjà présent
        cursor.execute("SELECT * FROM presence WHERE id_apprenant=%s AND date=%s", (id_apprenant, today))
        if cursor.fetchone():
            print(f"{nom} {prenom} est déjà marqué présent aujourd'hui.")
        else:
            cursor.execute("INSERT INTO presence (id_apprenant, date, statut) VALUES (%s, %s, %s)",
                           (id_apprenant, today, "présent"))
            conn.commit()
            print(f"{nom} {prenom} marqué présent.")

#  fonction  chercher les presents
def rechercher_apprenant():
    while True:
        # Utilisation de la fonction
        id_apprenant = saisir_id() 
        if id_apprenant == 0:       #  0 = quitter
            break

        cursor.execute("SELECT id, nom, prenom, promo FROM apprenants WHERE id=%s", (id_apprenant,))
        #  prendre le resutats  select sous de tuple grace au fonction fecthone
        apprenant = cursor.fetchone()
        if apprenant:
            id_, nom, prenom, promo = apprenant
            print(f"ID: {id_} | Nom: {nom} | Prénom: {prenom} | Promo: {promo}")
        else:
            print(f"Aucun apprenant trouvé avec l'ID {id_apprenant}.")

# Menu principal 
def menu():
    while True:
        print("\n--- Menu Pointage ---")
        print("1. Ajouter un apprenant")
        print("2. Enregistrer la présence")
        print("3. Afficher les présents")
        print("4. Rechercher un apprenant")
        print("5. Quitter")

        choix = input("Choix : ")
        if choix == "1":
            ajouter_apprenant()
        elif choix == "2":
            enregistrer_presence_()
        elif choix == "3":
            afficher_presents()
        elif choix == "4":
            rechercher_apprenant()
        elif choix == "5":
            print("Au revoir !")
            break
        else:
            print("Choix invalide.")

            

# Programme principal 
#  Exécute la fonction menu() uniquement si ce fichier est lancé

if __name__ == "__main__":
    menu()
    cursor.close()
    conn.close()