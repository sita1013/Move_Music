# script and add details to .env
# pip install google-api-python-client google-auth-oauthlib google-auth-httplib2
# https://copilot.microsoft.com/chats/GKtHmhWP6idGiDsirSjGh
import json
import time
import os
from dotenv import load_dotenv
from googleapiclient.discovery import build
from google_auth_oauthlib.flow import InstalledAppFlow

# Load .env file
load_dotenv()

# --- CONFIG ---
SPOTIFY_JSON = os.getenv("SPOTIFY_JSON", "spotify_playlists.json")
CLIENT_SECRET_PATH = os.getenv("YOUTUBE_CLIENT_SECRET", "client_secret.json")
SCOPES = ["https://www.googleapis.com/auth/youtube"]
# --------------

def youtube_auth():
    flow = InstalledAppFlow.from_client_secrets_file(
        CLIENT_SECRET_PATH, SCOPES
    )
    creds = flow.run_local_server(port=8080)
    return build("youtube", "v3", credentials=creds)

def create_youtube_playlist(youtube, title):
    request = youtube.playlists().insert(
        part="snippet,status",
        body={
            "snippet": {"title": title},
            "status": {"privacyStatus": "private"}
        }
    )
    response = request.execute()
    return response["id"]

def search_youtube_video(youtube, query):
    request = youtube.search().list(
        part="snippet",
        q=query,
        type="video",
        maxResults=1
    )
    response = request.execute()
    items = response.get("items", [])
    if not items:
        return None
    return items[0]["id"]["videoId"]

def add_video_to_playlist(youtube, playlist_id, video_id):
    request = youtube.playlistItems().insert(
        part="snippet",
        body={
            "snippet": {
                "playlistId": playlist_id,
                "resourceId": {
                    "kind": "youtube#video",
                    "videoId": video_id
                }
            }
        }
    )
    request.execute()

def import_playlists():
    youtube = youtube_auth()

    with open(SPOTIFY_JSON, "r", encoding="utf-8") as f:
        playlists = json.load(f)

    for playlist in playlists:
        print(f"Creating YouTube playlist: {playlist['name']}")
        yt_playlist_id = create_youtube_playlist(youtube, playlist["name"])

        for track in playlist["tracks"]:
            query = f"{track['title']} {track['artist']}"
            print(f"  Searching: {query}")

            video_id = search_youtube_video(youtube, query)
            if video_id:
                print(f"    Found → Adding to playlist")
                add_video_to_playlist(youtube, yt_playlist_id, video_id)
                time.sleep(0.5)  # avoid quota spikes
            else:
                print(f"    Not found on YouTube")

    print("All playlists imported.")

if __name__ == "__main__":
    import_playlists()
