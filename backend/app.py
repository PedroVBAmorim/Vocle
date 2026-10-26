# Sets up the daily song endpoints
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

'''
References/Notes for me later. 君は私じゃないなら、心配しないでね。

https://www.youtube.com/watch?v=14HTiBQEQ9M  How to set up MySQL with Flask Video
https://dev.to/goke/securing-your-flask-application-hashing-passwords-tutorial-2f0p
Figure out how to close connection.
'''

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

@app.route("/validateUser", methods=["POST"]) # Validates a login attempt against the stored username and hashed password.
def validate_user():
    data = request.get_json(silent=True) or {}
    username = data.get("username", "").strip()
    password = data.get("password", "")
    if not username or not password: # Username or password is missing, return an error response.
        return jsonify({"error": "Username and password are required"}), 400

    cur.execute("SELECT user_id, hashed_pass FROM users WHERE username = %s", (username,))
    row = cur.fetchone()
    if row is None or not check_password_hash(row[1], password): # Same error for unknown user and wrong password so usernames can't be probed.
        return jsonify({"error": "Invalid username or password"}), 401
    return jsonify({"message": "Login successful", "user_id": row[0], "username": username}), 200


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


# Checks a guess
@app.route("/api/daily-song/guess", methods=["POST"])
def guess_song():
    data = request.get_json(silent=True) or {}
    guess = data.get("guess", "").strip().lower()
    if not guess:
        return jsonify({"error": "No guess provided"}), 400
    return jsonify({"correct": guess == get_daily_song()["title"].lower()})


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
