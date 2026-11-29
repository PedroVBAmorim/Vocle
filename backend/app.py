
from datetime import date

from flask import Flask, jsonify, request
from flask_cors import CORS
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash, check_password_hash
import os
import mysql.connector
import iTunes
import re
import json
import threading

load_dotenv()

lock = threading.Lock()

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

    cur.execute("SELECT user_id, hashed_pass, admin FROM users WHERE username = %s", (username,))
    row = cur.fetchone()
    if row is None or not check_password_hash(row[1], password):
        return jsonify({"error": "Invalid username or password"}), 401
    return jsonify({"message": "User validated successfully", "user_id": row[0], "isAdmin": bool(row[2])}), 200

SONGS = [] #Local list to hold all songs in database. Better to use this than query the database every time you want to know song data. Resets when the server restarts so load needs to be done each time

@app.route("/clearTable", methods=["POST"]) # When called from frontend, clears the songdata table. Should probably be followed by populating the table again. ADMIN METHOD.
def clear_songs_table(): # Should be used to clear songdata table. 
    cur.execute("DELETE FROM songdata")
    SONGS.clear() 
    con.commit()
    return jsonify({"message": "SongData table cleared."}), 200

@app.route("/fillSongsTable", methods=["POST"]) #ADMIN METHOD.
def fill_songs_table():
    top_100_songs = iTunes.get_top_100() #Gets top 100 songs from iTunes. Will be used to provide the song's name, artist, and song_id. Doesn't provide the preview URL so lookup_itunes will be used to get the URL.
    song_data = [] #temporary list of song data to be inserted into database. Will hold tuples of song's name, artist, and preview URL.
    for song in top_100_songs:
        song_with_preview = iTunes.lookup_itunes(song["id"]) 
        if(song_with_preview is not None): #If the song has a preview URL, add it to song_data list.
            song_data.append((song["name"], song["artistName"], song_with_preview["preview"]))
    cur.executemany("INSERT INTO SongData (title, artist, preview_url) VALUES (%s, %s, %s)", song_data)
    con.commit()
    return jsonify({"message": "SongData table filled"}), 200

@app.route("/insertDailySong", methods=["POST"]) # Inserts a random song from SongData into DailySongData. ADMIN METHOD
def insert_daily_song(): 
    cur.execute("SELECT challenge_date FROM DailySongData WHERE challenge_date = CURDATE()")
    exists = cur.fetchone()
    if(exists is not None): #Check for existing song for today.
        return jsonify({"error": "Daily song already exists for today"}), 409
    cur.execute(
        "INSERT INTO DailySongDATA (challenge_date, title, artist, preview_url) " \
        "SELECT CURDATE(), title, artist, preview_url FROM SongData ORDER BY RAND() LIMIT 1" 
        )
    con.commit()
    return jsonify({"message": "Daily song inserted"}), 200

# Seconds of audio revealed per attempt
CLIP_LENGTHS = [1, 2, 4, 7, 11, 16]

#Stores each user's daily game progress (resets when Flask server restarts)
GAME_PROGRESS = {} #Dictionary type.

def load_songs():
    cur.execute("SELECT * FROM SongData")
    songs = cur.fetchall()
    SONGS.clear() 
    for song in songs:
        SONGS.append({
            "title": song[0],
            "artist": song[1],
            "preview_url": song[2]
        })

# Picks the song by date, so it changes daily
def load_daily_song():
    with lock:
        cur.execute("SELECT * FROM DailySongData WHERE challenge_date = CURDATE()")
        song = cur.fetchone() #Song is a tuple of challenge_date, title, artist, and preview
        if song is None:
            return None
        return { # Return a dictionary with these keys.
            "date": song[0].isoformat(),
            "title": song[1],
            "artist": song[2],
            "preview_url": song[3]
        }


# Song info without the answer
@app.route("/api/daily-song", methods=["GET"])
def daily_song():
    song = load_daily_song()
    if(song is None):
        return jsonify({"error": "No daily song has been set for today"}), 404
    return jsonify({
        "preview_url": song["preview_url"],
        "clip_lengths": CLIP_LENGTHS,
        "max_attempts": len(CLIP_LENGTHS),
        "date": date.today().isoformat(),
    })


def save_result(user_id, attempts, won, history):
    try:
        cur.execute(
            "INSERT INTO DailyResults "
            "(user_id, result_date, guesses, won, guess_history) "
            "VALUES (%s, %s, %s, %s, %s) "
            "ON DUPLICATE KEY UPDATE "
            "guesses = VALUES(guesses), "
            "won = VALUES(won), "
            "guess_history = VALUES(guess_history)",
            (
                user_id,
                date.today(),
                attempts,
                won,
                json.dumps(history)
            ),
        )
        con.commit()
    except mysql.connector.Error as e:
        con.rollback()
        print("save_result failed:", e)

@app.route("/api/daily-result/<int:user_id>", methods=["GET"])
def daily_result(user_id):
    with lock:
        try:
            cur.execute(
                """
                SELECT DailyResults.guesses,
                    DailyResults.won,
                    DailyResults.guess_history,
                    DailySongData.title,
                    DailySongData.artist
                FROM DailyResults
                JOIN DailySongData
                ON DailyResults.result_date = DailySongData.challenge_date
                WHERE DailyResults.user_id = %s
                AND DailyResults.result_date = %s
                LIMIT 1
                """,
                (user_id, date.today())
            )

            row = cur.fetchone()

            # User already completed today's game
            if row is not None:
                history = json.loads(row[2]) if row[2] else []

                return jsonify({
                    "completed": True,
                    "guesses": row[0],
                    "won": bool(row[1]),
                    "history": history,
                    "song": {
                        "title": row[3],
                        "artist": row[4]
                    }
                }), 200

            # User started today's game but has not finished
            game_key = (user_id, date.today().isoformat())
            progress = GAME_PROGRESS.get(game_key)

            if progress:
                return jsonify({
                    "completed": False,
                    "attempts": progress["attempts"],
                    "history": progress.get("history", [])
                }), 200

            # User has not played today
            return jsonify({
                "completed": False,
                "attempts": 0,
                "history": []
            }), 200

        except mysql.connector.Error as e:
            return jsonify({"error": str(e)}), 500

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

def clean_guess(title):
    title = title.strip()
    title = re.sub(r"[\[(].*", "", title).strip()
    return title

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

    song = load_daily_song()

    # Each user gets separate progress for each day.
    game_key = (user_id, date.today().isoformat()) #key of dictionary using the user's id and the current date.

    if game_key not in GAME_PROGRESS:
        GAME_PROGRESS[game_key] = {
            "attempts": 0,
            "finished": False,
            "won": False,
            "history": []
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
                "title": song["title"],
                "artist": song["artist"]
            }
        }), 409

    progress["attempts"] += 1

    correct = clean_guess(guess.lower()) == clean_guess(song["title"].lower())

    progress["history"].append({
        "text": guess,
        "correct": correct
    })

    # Correct guess
    if correct:
        progress["finished"] = True
        progress["won"] = True
        save_result(user_id, progress["attempts"], True, progress["history"])

        return jsonify({
            "correct": True,
            "game_over": True,
            "attempt": progress["attempts"],
            "attempts_remaining": 6 - progress["attempts"],
            "message": "Correct!",
            "song": {
                "title": song["title"],
                "artist": song["artist"]
            }
        }), 200

    # Sixth incorrect guess
    if progress["attempts"] >= 6:
        progress["finished"] = True
        save_result(user_id, progress["attempts"], False, progress["history"])

        return jsonify({
            "correct": False,
            "game_over": True,
            "attempt": progress["attempts"],
            "attempts_remaining": 0,
            "message": "Good try! Here's today's song.",
            "song": {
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
    song = load_daily_song()
    return jsonify({"title": song["title"], "artist": song["artist"]})


# All songs, for the dropdown
@app.route("/api/songs", methods=["GET"])
def song_list():
    return jsonify([{"title": s["title"], "artist": s["artist"]} for s in SONGS])


if __name__ == "__main__":
    app.run(debug=True, port=5000)
