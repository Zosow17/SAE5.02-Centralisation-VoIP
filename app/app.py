from flask import Flask, render_template, request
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


        connexion.close()


        if sites:
            ville = sites[0]["adresse"]
        else:
            ville = "Non renseignée"


        return render_template(
            "client.html",
            client=client,
            sites=sites,
            ville=ville
        )


    except Exception as erreur:
        return f"Erreur : {erreur}", 500


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000
    )