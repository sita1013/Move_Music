import os
import json
from dotenv import load_dotenv
import spotipy
from spotipy.oauth2 import SpotifyOAuth

# Load .env file
load_dotenv()

CLIENT_ID = os.getenv("SPOTIFY_CLIENT_ID")
CLIENT_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET")
REDIRECT_URI = os.getenv("SPOTIFY_REDIRECT_URI")
SCOPE = "playlist-read-private playlist-read-collaborative"
OUTPUT_FILE = "spotify_playlists.json"

sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
    client_id=CLIENT_ID,
    client_secret=CLIENT_SECRET,
    redirect_uri=REDIRECT_URI,
    scope=SCOPE
))

def export_playlists_json():
    playlists = sp.current_user_playlists()
    data = []

    for playlist in playlists["items"]:
        playlist_info = {
            "name": playlist["name"],
            "id": playlist["id"],
            "tracks": []
        }

        tracks = sp.playlist_tracks(playlist["id"])
        for item in tracks["items"]:
            track = item["track"]
            if track:
                playlist_info["tracks"].append({
                    "title": track["name"],
                    "artist": track["artists"][0]["name"]
                })

        data.append(playlist_info)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)

export_playlists_json()
print("Exported playlists to JSON.")
