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
                sql = """
                    SELECT id, nom, email, domaine, telephone
                    FROM clients
                    WHERE nom LIKE %s
                       OR email LIKE %s
                       OR domaine LIKE %s
                    ORDER BY nom
                """

                valeur = f"%{recherche}%"

                cursor.execute(
                    sql,
                    (valeur, valeur, valeur)
                )

            else:
                cursor.execute("""
                    SELECT id, nom, email, domaine, telephone
                    FROM clients
                    ORDER BY nom
                """)

            clients = cursor.fetchall()

        connexion.close()

        return render_template(
            "index.html",
            database_ok=True,
            clients=clients,
            recherche=recherche
        )

    except Exception as erreur:
        return render_template(
            "index.html",
            database_ok=False,
            erreur=str(erreur),
            clients=[],
            recherche=recherche
        ), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
