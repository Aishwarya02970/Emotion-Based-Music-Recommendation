"""
Music Recommendation Module.

Loads the sample song dataset (dataset/songs.csv), maps detected emotions
to target musical moods and genres, and supports filtering by Language,
Genre, and Mood.
"""

import csv
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_PATH = os.path.join(BASE_DIR, "dataset", "songs.csv")

SUPPORTED_LANGUAGES = ["English", "Hindi", "Kannada", "Telugu"]
SUPPORTED_GENRES = ["Pop", "Classical", "Instrumental", "Rock", "Jazz", "Acoustic"]

EMOTION_RECOMMENDATION_MAP = {
    "Happy": {
        "moods": ["Happy", "Upbeat"],
        "genres": ["Pop", "Rock", "Jazz"],
        "description": "Happy, upbeat, and pop tracks to amplify your joyful energy.",
    },
    "Sad": {
        "moods": ["Calm", "Soothing", "Motivational"],
        "genres": ["Acoustic", "Classical", "Pop", "Instrumental"],
        "description": "Calm, soothing, and motivational songs to gently comfort and uplift you.",
    },
    "Angry": {
        "moods": ["Relaxing", "Instrumental"],
        "genres": ["Instrumental", "Classical", "Acoustic"],
        "description": "Relaxing and instrumental compositions to ease intensity and restore calm.",
    },
    "Stressed": {
        "moods": ["Meditation", "Peaceful", "Soft"],
        "genres": ["Classical", "Instrumental", "Acoustic"],
        "description": "Meditation, peaceful, and soft melodies crafted to melt away tension.",
    },
    "Relaxed": {
        "moods": ["Ambient", "Acoustic"],
        "genres": ["Acoustic", "Jazz", "Instrumental"],
        "description": "Ambient and acoustic soundscapes tailored to your serene mood.",
    },
    "Energetic": {
        "moods": ["Dance", "Workout", "Upbeat"],
        "genres": ["Pop", "Rock", "Jazz"],
        "description": "Dance, workout, and upbeat anthems to match your high vitality.",
    },
    "Neutral": {
        "moods": ["Soft Pop", "Balanced"],
        "genres": ["Pop", "Acoustic", "Jazz"],
        "description": "Soft pop and balanced tracks for smooth, easy everyday listening.",
    },
}


def load_songs():
    """Load all songs from dataset/songs.csv as a list of dictionaries."""
    songs = []
    if not os.path.exists(DATASET_PATH):
        return songs

    with open(DATASET_PATH, mode="r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            songs.append(
                {
                    "song_id": int(row["song_id"]),
                    "song_name": row["song_name"].strip(),
                    "artist": row["artist"].strip(),
                    "genre": row["genre"].strip(),
                    "language": row["language"].strip(),
                    "mood": row["mood"].strip(),
                    "music_url": row["music_url"].strip(),
                }
            )
    return songs


def get_all_moods():
    """Return sorted unique moods present in the song dataset."""
    songs = load_songs()
    return sorted({song["mood"] for song in songs})


def get_song_by_id(song_id):
    """Retrieve a single song dictionary by its song_id, or None."""
    for song in load_songs():
        if song["song_id"] == int(song_id):
            return song
    return None


def get_recommendations(emotion=None, language="All", genre="All", mood="All"):
    """
    Recommend songs matching the detected emotion and optional user filters.

    If `emotion` is provided and valid (and not "All"), songs are matched to the
    target moods defined in EMOTION_RECOMMENDATION_MAP. If the user explicitly
    selects a specific Mood filter outside the emotion's moods, or selects
    emotion="All", we still honor their explicit filter cleanly.
    """
    songs = load_songs()
    language = (language or "All").strip()
    genre = (genre or "All").strip()
    mood = (mood or "All").strip()

    # Step 1: Match by detected emotion unless browsing All or filtering to a specific mood
    if emotion and emotion != "All" and emotion in EMOTION_RECOMMENDATION_MAP:
        target_moods = {m.lower() for m in EMOTION_RECOMMENDATION_MAP[emotion]["moods"]}
        if mood != "All" and mood.lower() not in target_moods:
            # User explicitly chose a different mood filter; search full catalog for that mood
            candidates = list(songs)
        else:
            candidates = [s for s in songs if s["mood"].lower() in target_moods]
    else:
        candidates = list(songs)

    # Step 2: Apply Language, Genre, and Mood filters
    filtered = []
    for song in candidates:
        if language != "All" and song["language"].lower() != language.lower():
            continue
        if genre != "All" and song["genre"].lower() != genre.lower():
            continue
        if mood != "All" and song["mood"].lower() != mood.lower():
            continue
        filtered.append(song)

    return filtered
