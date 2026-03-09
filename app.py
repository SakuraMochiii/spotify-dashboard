import os
import uuid
from flask import Flask, redirect, request, session, render_template, url_for
from dotenv import load_dotenv
import spotipy
from spotipy.oauth2 import SpotifyOAuth

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-secret-key")

SCOPE = "user-top-read user-read-recently-played"


def get_spotify_oauth():
    cache_path = f".spotify_cache_{session.get('uuid', 'default')}"
    return SpotifyOAuth(
        client_id=os.getenv("SPOTIPY_CLIENT_ID"),
        client_secret=os.getenv("SPOTIPY_CLIENT_SECRET"),
        redirect_uri=os.getenv("SPOTIPY_REDIRECT_URI"),
        scope=SCOPE,
        cache_path=cache_path,
        show_dialog=True,
    )


def get_spotify_client():
    oauth = get_spotify_oauth()
    token_info = oauth.get_cached_token()
    if not token_info:
        return None
    if oauth.is_token_expired(token_info):
        token_info = oauth.refresh_access_token(token_info["refresh_token"])
    return spotipy.Spotify(auth=token_info["access_token"])


@app.route("/")
def index():
    sp = get_spotify_client()
    if not sp:
        return render_template("login.html")
    return redirect(url_for("dashboard"))


@app.route("/login")
def login():
    session["uuid"] = str(uuid.uuid4())
    oauth = get_spotify_oauth()
    auth_url = oauth.get_authorize_url()
    return redirect(auth_url)


@app.route("/callback")
def callback():
    oauth = get_spotify_oauth()
    code = request.args.get("code")
    if code:
        oauth.get_access_token(code)
    return redirect(url_for("dashboard"))


@app.route("/logout")
def logout():
    cache_path = f".spotify_cache_{session.get('uuid', 'default')}"
    if os.path.exists(cache_path):
        os.remove(cache_path)
    session.clear()
    return redirect(url_for("index"))


@app.route("/dashboard")
def dashboard():
    sp = get_spotify_client()
    if not sp:
        return redirect(url_for("index"))

    time_range = request.args.get("time_range", "medium_term")
    valid_ranges = {"short_term", "medium_term", "long_term"}
    if time_range not in valid_ranges:
        time_range = "medium_term"

    range_labels = {
        "short_term": "Last 4 Weeks",
        "medium_term": "Last 6 Months",
        "long_term": "All Time",
    }

    top_tracks = sp.current_user_top_tracks(limit=20, time_range=time_range)
    top_artists = sp.current_user_top_artists(limit=20, time_range=time_range)
    recent = sp.current_user_recently_played(limit=20)

    user = sp.current_user()

    return render_template(
        "dashboard.html",
        user=user,
        top_tracks=top_tracks["items"],
        top_artists=top_artists["items"],
        recent_tracks=recent["items"],
        time_range=time_range,
        range_labels=range_labels,
    )


@app.route("/recommendations")
def recommendations():
    sp = get_spotify_client()
    if not sp:
        return redirect(url_for("index"))

    time_range = request.args.get("time_range", "short_term")
    valid_ranges = {"short_term", "medium_term", "long_term"}
    if time_range not in valid_ranges:
        time_range = "short_term"

    range_labels = {
        "short_term": "Last 4 Weeks",
        "medium_term": "Last 6 Months",
        "long_term": "All Time",
    }

    top_artists = sp.current_user_top_artists(limit=5, time_range=time_range)
    seed_artists = top_artists["items"][:5]

    # Collect top track/artist IDs so we can exclude them
    top_tracks = sp.current_user_top_tracks(limit=50, time_range=time_range)
    top_track_ids = {t["id"] for t in top_tracks["items"]}
    top_artist_ids = {a["id"] for a in seed_artists}

    # Search by each top artist name — Spotify returns related tracks naturally
    seen_track_ids = set()
    recommended_tracks = []

    for artist in seed_artists:
        results = sp.search(q=artist["name"], type="track", limit=10)
        for track in results["tracks"]["items"]:
            track_artist_ids = {a["id"] for a in track["artists"]}
            if (
                track["id"] not in seen_track_ids
                and track["id"] not in top_track_ids
                and not track_artist_ids & top_artist_ids
            ):
                seen_track_ids.add(track["id"])
                recommended_tracks.append(track)
            if len(recommended_tracks) >= 30:
                break
        if len(recommended_tracks) >= 30:
            break

    user = sp.current_user()

    return render_template(
        "recommendations.html",
        user=user,
        recommendations=recommended_tracks,
        seed_artists=seed_artists,
        time_range=time_range,
        range_labels=range_labels,
    )


@app.route("/album/<album_id>")
def album_detail(album_id):
    sp = get_spotify_client()
    if not sp:
        return redirect(url_for("index"))

    album = sp.album(album_id)
    return render_template("album.html", album=album)


if __name__ == "__main__":
    app.run(debug=True, port=5050)
