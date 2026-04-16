from database import get_connection
from datetime import datetime


#pour les presence automatique
def enregistrer_presence(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    now = datetime.now()
    date_jour = now.date()

    # vérifier si entrée existe déjà aujourd’hui
    cursor.execute("""
        SELECT id FROM presences
        WHERE agent_id=%s AND date_jour=%s
    """, (user_id, date_jour))

    result = cursor.fetchone()

    if result:
        cursor.execute("""
            UPDATE presences
            SET heure_sortie=%s
            WHERE agent_id=%s AND date_jour=%s
        """, (now, user_id, date_jour))
        print("Sortie enregistrée")

    else:
        cursor.execute("""
            INSERT INTO presences (agent_id, date_jour, heure_entree)
            VALUES (%s, %s, %s)
        """, (user_id, date_jour, now))
        print(" Entrée enregistrée")

    conn.commit()
    cursor.close()
    conn.close()