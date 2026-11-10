
from datetime import date

from flask import Flask, jsonify, request
from flask_cors import CORS
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash, check_password_hash
import os
import mysql.connector

load_dotenv()

app = Flask(__name__)
CORS(app)  # lets React call this


con=mysql.connector.connect( # Establishes a connection to the MySQL database using environment variables for configuration.
    host=os.getenv("DB_HOST"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME"),
    port=int(os.getenv("DB_PORT"))
)

cur=con.cursor() # Creates a cursor object to interact with the database.

@app.route("/insertUser", methods=["POST"]) # Inserts a new user into the database. 
def insert_user():
    data = request.get_json(silent=True) or {}
    username = data.get("username", "").strip()
    password = data.get("password", "")
    if not username or not password: # Username or password is missing, return an error response.
        return jsonify({"error": "Username and password are required"}), 400
    if len(username) > 15: # Username must be 15 characters or less, return an error response.
        return jsonify({"error": "Username must be 15 characters or less"}), 400

    cur.execute("SELECT username FROM users WHERE username = %s", (username,)) # Checks if the username already exists in the database.
    if cur.fetchone() is not None: # If the username already exists, return an error response.
        return jsonify({"error": "Username already exists"}), 409
    else:
        cur.execute("INSERT INTO users (username, hashed_pass) VALUES (%s, %s)", (username, generate_password_hash(password))) # Inserts the new user into the database with a hashed password.
        con.commit() # Commit change to DB
        return jsonify({"message": "User created successfully"}), 201

@app.route("/validateUser", methods=["POST"])
def validate_user():
    data = request.get_json(silent=True) or {}
    username = data.get("username", "").strip()
    password = data.get("password", "")
    if not username or not password:
        return jsonify({"error": "Username and password are required"}), 400

    cur.execute("SELECT user_id, hashed_pass FROM users WHERE username = %s", (username,))
    row = cur.fetchone()
    if row is None or not check_password_hash(row[1], password):
        return jsonify({"error": "Invalid username or password"}), 401
    return jsonify({"message": "User validated successfully", "user_id": row[0]}), 200


# Hardcoded for now, replace with API later
SONGS = [
    {"id": 1, "title": "Blinding Lights", "artist": "The Weeknd", "preview_url": ""},
    {"id": 2, "title": "Levitating", "artist": "Dua Lipa", "preview_url": ""},
    {"id": 3, "title": "Shape of You", "artist": "Ed Sheeran", "preview_url": ""},
    {"id": 4, "title": "Bad Guy", "artist": "Billie Eilish", "preview_url": ""},
    {"id": 5, "title": "Uptown Funk", "artist": "Mark Ronson", "preview_url": ""},
    {"id": 6, "title": "Rolling in the Deep", "artist": "Adele", "preview_url": ""},
    {"id": 7, "title": "Someone Like You", "artist": "Adele", "preview_url": ""},
    {"id": 8, "title": "Sunflower", "artist": "Post Malone", "preview_url": ""},
    {"id": 9, "title": "Stay", "artist": "The Kid LAROI", "preview_url": ""},
    {"id": 10, "title": "As It Was", "artist": "Harry Styles", "preview_url": ""},
]

# Seconds of audio revealed per attempt
CLIP_LENGTHS = [1, 2, 4, 7, 11, 16]

#Stores each user's daily game progress (resets when Flask server restarts)
GAME_PROGRESS = {} #Dictionary type.


# Picks the song by date, so it changes daily
def get_daily_song():
    return SONGS[date.today().toordinal() % len(SONGS)]


# Song info without the answer
@app.route("/api/daily-song", methods=["GET"])
def daily_song():
    song = get_daily_song()
    return jsonify({
        "id": song["id"],
        "preview_url": song["preview_url"],
        "clip_lengths": CLIP_LENGTHS,
        "max_attempts": len(CLIP_LENGTHS),
        "date": date.today().isoformat(),
    })


def save_result(user_id, song_id, attempts, won):
    try:
        cur.execute(
            "INSERT INTO DailyResults (user_id, song_id, result_date, guesses, won) "
            "VALUES (%s, %s, %s, %s, %s) "
            "ON DUPLICATE KEY UPDATE guesses = VALUES(guesses), won = VALUES(won)",
            (user_id, song_id, date.today(), attempts, won),
        )
        con.commit()
    except mysql.connector.Error as e:
        con.rollback()
        print("save_result failed:", e)

@app.route("/api/daily-ranking", methods=["GET"])
def daily_ranking():
    try:
        cur.execute(
            """
            SELECT users.username, DailyResults.guesses
            FROM DailyResults
            JOIN users ON DailyResults.user_id = users.user_id
            WHERE DailyResults.result_date = %s
              AND DailyResults.won = TRUE
            ORDER BY DailyResults.guesses ASC
            """,
            (date.today(),)
        )

        results = cur.fetchall()

        rankings = []

        for index, row in enumerate(results):
            username = row[0]
            guesses = row[1]

            rankings.append({
                "rank": index + 1,
                "username": username,
                "guesses": guesses,
                "revealed_seconds": CLIP_LENGTHS[guesses - 1]
            })

        return jsonify(rankings), 200

    except mysql.connector.Error as e:
        return jsonify({"error": str(e)}), 500


# Checks a guess
@app.route("/api/daily-song/guess", methods=["POST"])
def guess_song():
    data = request.get_json(silent=True) or {}

    guess = data.get("guess", "").strip()
    
    if not guess:
        return jsonify({"error": "No guess provided"}), 400

    user_id = data.get("user_id")
    if user_id is None:
        return jsonify({"error": "Login required"}), 401

    song = get_daily_song()

    # Each user gets separate progress for each day.
    game_key = (user_id, date.today().isoformat()) #key of dictionary using the user's id and the current date.

    if game_key not in GAME_PROGRESS:
        GAME_PROGRESS[game_key] = {
            "attempts": 0,
            "finished": False,
            "won": False
        }

    progress = GAME_PROGRESS[game_key]

    # Prevent guesses after game is finished.
    if progress["finished"]:
        return jsonify({
            "error": "Game already finished",
            "correct": progress["won"],
            "game_over": True,
            "attempts": progress["attempts"],
            "song": {
                "id": song["id"],
                "title": song["title"],
                "artist": song["artist"]
            }
        }), 409

    progress["attempts"] += 1

    correct = guess.lower() == song["title"].lower()

    # Correct guess
    if correct:
        progress["finished"] = True
        progress["won"] = True
        save_result(user_id, song["id"], progress["attempts"], True)

        return jsonify({
            "correct": True,
            "game_over": True,
            "attempt": progress["attempts"],
            "attempts_remaining": 6 - progress["attempts"],
            "message": "Correct!",
            "song": {
                "id": song["id"],
                "title": song["title"],
                "artist": song["artist"]
            }
        }), 200

    # Sixth incorrect guess
    if progress["attempts"] >= 6:
        progress["finished"] = True
        save_result(user_id, song["id"], progress["attempts"], False)

        return jsonify({
            "correct": False,
            "game_over": True,
            "attempt": progress["attempts"],
            "attempts_remaining": 0,
            "message": "Good try! Here's today's song.",
            "song": {
                "id": song["id"],
                "title": song["title"],
                "artist": song["artist"]
            }
        }), 200

    # Incorrect guess with attempts remaining
    return jsonify({
        "correct": False,
        "game_over": False,
        "attempt": progress["attempts"],
        "attempts_remaining": 6 - progress["attempts"],
        "message": "Incorrect, try again."
    }), 200


# Reveals the answer
@app.route("/api/daily-song/reveal", methods=["GET"])
def reveal_song():
    song = get_daily_song()
    return jsonify({"title": song["title"], "artist": song["artist"]})


# All songs, for the dropdown
@app.route("/api/songs", methods=["GET"])
def song_list():
    return jsonify([{"id": s["id"], "title": s["title"], "artist": s["artist"]} for s in SONGS])


if __name__ == "__main__":
    app.run(debug=True, port=5000)
