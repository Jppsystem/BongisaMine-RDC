import mysql.connector

#connexion à la bd
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Gra26ce10",
        database="minetrace"
    )
