from flask import Flask, render_template, request, redirect, url_for
import pymysql
import os


app = Flask(__name__)


DB_HOST = os.getenv("DB_HOST", "sae502-mariadb")
DB_NAME = os.getenv("DB_NAME", "centralis_db")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")


def get_db_connection():
    return pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        cursorclass=pymysql.cursors.DictCursor
    )


@app.route("/")
def accueil():
    recherche = request.args.get("q", "").strip()

    try:
        connexion = get_db_connection()

        with connexion.cursor() as cursor:

            if recherche:
                valeur = f"%{recherche}%"

                cursor.execute("""
                    SELECT
                        id,
                        nom,
                        email,
                        domaine,
                        telephone
                    FROM clients
                    WHERE nom LIKE %s
                       OR email LIKE %s
                       OR domaine LIKE %s
                    ORDER BY nom
                """, (
                    valeur,
                    valeur,
                    valeur
                ))

            else:
                cursor.execute("""
                    SELECT
                        id,
                        nom,
                        email,
                        domaine,
                        telephone
                    FROM clients
                    ORDER BY nom
                """)

            clients = cursor.fetchall()

        connexion.close()

        return render_template(
            "index.html",
            clients=clients,
            recherche=recherche,
            database_ok=True
        )

    except Exception as erreur:
        return render_template(
            "index.html",
            clients=[],
            recherche=recherche,
            database_ok=False,
            erreur=str(erreur)
        ), 500


@app.route("/client/<int:client_id>")
def fiche_client(client_id):
    try:
        connexion = get_db_connection()

        with connexion.cursor() as cursor:

            cursor.execute("""
                SELECT
                    id,
                    nom,
                    email,
                    domaine,
                    telephone
                FROM clients
                WHERE id = %s
            """, (client_id,))

            client = cursor.fetchone()

            if client is None:
                connexion.close()
                return "Client introuvable", 404


            cursor.execute("""
                SELECT
                    id,
                    nom,
                    adresse,
                    ip_publique,
                    operateur,
                    systeme_telephonique
                FROM sites
                WHERE client_id = %s
                ORDER BY nom
            """, (client_id,))

            sites = cursor.fetchall()


            for site in sites:

                cursor.execute("""
                    SELECT
                        type_info,
                        valeur
                    FROM infos_techniques
                    WHERE site_id = %s
                    ORDER BY CASE type_info
                        WHEN 'Connexion principale' THEN 1
                        WHEN 'Connexion de secours' THEN 2
                        WHEN 'Mot de passe système' THEN 3
                        ELSE 4
                    END
                """, (site["id"],))

                site["infos"] = cursor.fetchall()


            cursor.execute("""
                SELECT
                    tickets.id,
                    tickets.contact_email,
                    tickets.objet,
                    tickets.description,
                    tickets.statut,
                    tickets.date_creation,
                    sites.nom AS site_nom
                FROM tickets

                LEFT JOIN sites
                    ON tickets.site_id = sites.id

                WHERE tickets.client_id = %s

                ORDER BY tickets.date_creation DESC
            """, (client_id,))

            tickets = cursor.fetchall()


        connexion.close()


        if sites:
            ville = sites[0]["adresse"]
        else:
            ville = "Non renseignée"


        return render_template(
            "client.html",
            client=client,
            sites=sites,
            ville=ville,
            tickets=tickets
        )


    except Exception as erreur:
        return f"Erreur : {erreur}", 500


@app.route(
    "/ticket/nouveau",
    methods=["GET", "POST"]
)
def nouveau_ticket():

    client = None
    sites = []

    contact_email = ""
    objet = ""
    description = ""

    erreur = None


    if request.method == "POST":

        contact_email = request.form.get(
            "contact_email",
            ""
        ).strip().lower()

        objet = request.form.get(
            "objet",
            ""
        ).strip()

        description = request.form.get(
            "description",
            ""
        ).strip()

        action = request.form.get(
            "action",
            "rechercher"
        )


        # Vérification simple de l'adresse email
        if "@" not in contact_email:

            erreur = "Adresse email invalide."

            return render_template(
                "ticket.html",
                client=None,
                sites=[],
                contact_email=contact_email,
                objet=objet,
                description=description,
                erreur=erreur
            )


        # Exemple :
        #
        # amina.diallo@client-b.example
        #
        # devient :
        #
        # client-b.example

        domaine = contact_email.rsplit(
            "@",
            1
        )[1]


        try:

            connexion = get_db_connection()

            with connexion.cursor() as cursor:

                # Recherche de l'entreprise grâce
                # au domaine de l'adresse email

                cursor.execute("""
                    SELECT
                        id,
                        nom,
                        email,
                        domaine,
                        telephone
                    FROM clients
                    WHERE LOWER(domaine) = %s
                """, (domaine,))

                client = cursor.fetchone()


                if client is None:

                    connexion.close()

                    return render_template(
                        "ticket.html",
                        client=None,
                        sites=[],
                        contact_email=contact_email,
                        objet=objet,
                        description=description,
                        erreur="Aucune entreprise trouvée pour ce domaine."
                    )


                # Recherche des informations
                # techniques du client

                cursor.execute("""
                    SELECT
                        id,
                        nom,
                        adresse,
                        ip_publique,
                        operateur,
                        systeme_telephonique
                    FROM sites
                    WHERE client_id = %s
                    ORDER BY nom
                """, (client["id"],))

                sites = cursor.fetchall()


                for site in sites:

                    cursor.execute("""
                        SELECT
                            type_info,
                            valeur
                        FROM infos_techniques
                        WHERE site_id = %s
                        ORDER BY CASE type_info
                            WHEN 'Connexion principale' THEN 1
                            WHEN 'Connexion de secours' THEN 2
                            WHEN 'Mot de passe système' THEN 3
                            ELSE 4
                        END
                    """, (site["id"],))

                    site["infos"] = cursor.fetchall()


                # Si le technicien clique seulement
                # sur "Rechercher l'entreprise",
                # on affiche les informations.

                if action == "rechercher":

                    connexion.close()

                    return render_template(
                        "ticket.html",
                        client=client,
                        sites=sites,
                        contact_email=contact_email,
                        objet=objet,
                        description=description,
                        erreur=None
                    )


                # Si le technicien clique sur
                # "Créer le ticket"

                if action == "creer":

                    if not objet:

                        connexion.close()

                        return render_template(
                            "ticket.html",
                            client=client,
                            sites=sites,
                            contact_email=contact_email,
                            objet=objet,
                            description=description,
                            erreur="L'objet du ticket est obligatoire."
                        )


                    site_id = request.form.get(
                        "site_id"
                    )


                    # Vérification que le site
                    # appartient bien au client détecté

                    cursor.execute("""
                        SELECT id
                        FROM sites
                        WHERE id = %s
                        AND client_id = %s
                    """, (
                        site_id,
                        client["id"]
                    ))

                    site_valide = cursor.fetchone()


                    if site_valide is None:

                        connexion.close()

                        return "Site invalide", 400


                    # Création du ticket

                    cursor.execute("""
                        INSERT INTO tickets (
                            client_id,
                            site_id,
                            contact_email,
                            objet,
                            description,
                            statut
                        )
                        VALUES (
                            %s,
                            %s,
                            %s,
                            %s,
                            %s,
                            'Ouvert'
                        )
                    """, (
                        client["id"],
                        site_id,
                        contact_email,
                        objet,
                        description
                    ))


                    connexion.commit()

                    connexion.close()


                    return redirect(
                        url_for(
                            "fiche_client",
                            client_id=client["id"]
                        )
                    )


            connexion.close()


        except Exception as erreur_sql:

            return f"Erreur : {erreur_sql}", 500


    return render_template(
        "ticket.html",
        client=client,
        sites=sites,
        contact_email=contact_email,
        objet=objet,
        description=description,
        erreur=erreur
    )


if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000
    )