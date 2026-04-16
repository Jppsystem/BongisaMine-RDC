import bcrypt
from database import get_connection

# 🔑 HASH PASSWORD
def hash_password(password):
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

# 🔍 VERIFY PASSWORD
def verify_password(password, hashed):
    return bcrypt.checkpw(password.encode('utf-8'), hashed)

# 👤 CREATE USER
def create_user(nom, prenom, username, password, role_id):
    conn = get_connection()
    cursor = conn.cursor()

    hashed_password = hash_password(password)

    query = """
    INSERT INTO users (nom, prenom, username, password_hash, role_id)
    VALUES (%s, %s, %s, %s, %s)
    """

    cursor.execute(query, (nom, prenom, username, hashed_password, role_id))
    conn.commit()

    cursor.close()
    conn.close()

# 🔓 LOGIN
def login(username, password):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM users WHERE username=%s", (username,))
    user = cursor.fetchone()

    if user and verify_password(password, user['password_hash'].encode()):
        return user
    return None