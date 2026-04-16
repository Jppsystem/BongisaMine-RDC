import face_recognition
import numpy as np
from database import get_connection
from presence_service import enregistrer_presence
import cv2 as cv
import pickle
import time
import os

ENCODING_FILE = "encodings/encodings.pkl"

#Charger encodages
def load_encodings():
    if not os.path.exists(ENCODING_FILE):
        return [], []

    try:
        with open(ENCODING_FILE, "rb") as f:
            data = pickle.load(f)
        return data.get("encodings", []), data.get("user_ids", [])
    except Exception as e:
        print(f"Erreur lors du chargement des encodages: {e}")
        return [], []

#Sauvegarder encodages
def save_encodings(encodings, user_ids):
    os.makedirs("encodings", exist_ok=True)

    with open(ENCODING_FILE, "wb") as f:
        pickle.dump({
            "encodings": encodings,
            "user_ids": user_ids
        }, f)

#Ajouter un visage
def add_face(image_path, user_id):
    print("Ajout en cours...")
    image = face_recognition.load_image_file(image_path)
    print("image:", image_path)
    encodings = face_recognition.face_encodings(image)
    print("User Id : ", user_id)

    if len(encodings) == 0:
        print("Aucun visage détecté")
        return False

    encoding = encodings[0]

    known_encodings, user_ids = load_encodings()

    known_encodings.append(encoding)
    user_ids.append(user_id)

    save_encodings(known_encodings, user_ids)
    print("Visage ajouté avec succès")

    return True

#reconnaissance + enregistrement présence
def recognize_face_auto():
    known_encodings, user_ids = load_encodings()

    capture = cv.VideoCapture(0)
    print("Système lancé...")

    if len(known_encodings) == 0:
        print("Aucun visage enregistré")
        return  

    last_seen = {}
    last_unknown = 0

    recognition_buffer = {}  # mémoire de validation (user_id: count)

    COOLDOWN = 10
    UNKNOWN_COOLDOWN = 5
    THRESHOLD = 0.5
    REQUIRED_FRAMES = 3  # nombre de validations nécessaires

    process_frame = True

    while True:
        ret, frame = capture.read()

        if not ret:
            print("Erreur caméra")
            break

        if process_frame:
            small_frame = cv.resize(frame, (0, 0), fx=0.5, fy=0.5)
            rgb = cv.cvtColor(small_frame, cv.COLOR_BGR2RGB)

            faces = face_recognition.face_locations(rgb)
            encodings = face_recognition.face_encodings(rgb, faces)

            for encoding, face in zip(encodings, faces):

                distances = face_recognition.face_distance(known_encodings, encoding)

                if len(distances) == 0:
                    continue

                best_match_index = np.argmin(distances)
                best_distance = distances[best_match_index]

                top, right, bottom, left = [v * 2 for v in face]

                if best_distance < THRESHOLD:

                    user_id = user_ids[best_match_index]

                    # accumulation de validation
                    recognition_buffer[user_id] = recognition_buffer.get(user_id, 0) + 1

                    if recognition_buffer[user_id] >= REQUIRED_FRAMES:

                        current_time = time.time()

                        if user_id not in last_seen or (current_time - last_seen[user_id]) > COOLDOWN:

                            print(f"✅ Accès autorisé ID: {user_id} | distance: {best_distance}")

                            enregistrer_presence(user_id)

                            last_seen[user_id] = current_time

                        recognition_buffer[user_id] = 0  # reset après validation

                    cv.rectangle(frame, (left, top), (right, bottom), (0,255,0), 2)
                    cv.putText(frame, f"ID {user_id}", (left, top-10),
                               cv.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,0), 2)

                else:
                    current_time = time.time()

                    if (current_time - last_unknown) > UNKNOWN_COOLDOWN:
                        print("❌ Accès refusé")
                        last_unknown = current_time

                    cv.rectangle(frame, (left, top), (right, bottom), (0,0,255), 2)
                    cv.putText(frame, "Inconnu", (left, top-10),
                               cv.FONT_HERSHEY_SIMPLEX, 0.7, (0,0,255), 2)

        process_frame = not process_frame

        cv.imshow("Reconnaissance Auto", frame)

        if cv.waitKey(1) & 0xFF == ord('q'):
            break

    capture.release()
    cv.destroyAllWindows()