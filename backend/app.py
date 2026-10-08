# Sets up the daily song endpoints
from datetime import date

from flask import Flask, jsonify, request
from flask_cors import CORS
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)  # lets React call this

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
