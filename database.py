"""
SQLite Persistence Layer for Emotion Analyses and Music Recommendations.
"""

import json
import os
import sqlite3
from collections import Counter
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "emotion_music.db")


def get_connection():
    """Return a SQLite connection with Row factory enabled."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialize SQLite schema if it does not already exist."""
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS emotion_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                happiness REAL NOT NULL,
                sadness REAL NOT NULL,
                anger REAL NOT NULL,
                stress REAL NOT NULL,
                energy REAL NOT NULL,
                calmness REAL NOT NULL,
                emotion_score REAL NOT NULL,
                detected_emotion TEXT NOT NULL,
                explanation TEXT NOT NULL,
                fuzzy_details_json TEXT NOT NULL,
                recommended_songs_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


def _row_to_dict(row):
    """Convert a sqlite3.Row into a rich Python dictionary with parsed JSON fields."""
    if row is None:
        return None
    record = dict(row)
    record["fuzzy_details"] = json.loads(record.pop("fuzzy_details_json", "{}") or "{}")
    record["recommended_songs"] = json.loads(
        record.pop("recommended_songs_json", "[]") or "[]"
    )
    return record


def save_analysis(analysis_result, recommended_songs):
    """Persist an emotion analysis and its recommended songs into SQLite."""
    inputs = analysis_result["inputs"]
    fuzzy_details = {
        "memberships": analysis_result["memberships"],
        "output_memberships": analysis_result["output_memberships"],
        "fired_rules": analysis_result["fired_rules"],
        "total_fired_rules": analysis_result["total_fired_rules"],
        "aggregated_curve": analysis_result["aggregated_curve"],
        "emoji": analysis_result["emoji"],
        "color": analysis_result["color"],
        "gradient": analysis_result["gradient"],
        "tagline": analysis_result["tagline"],
    }
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO emotion_history (
                happiness, sadness, anger, stress, energy, calmness,
                emotion_score, detected_emotion, explanation,
                fuzzy_details_json, recommended_songs_json, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                inputs["happiness"],
                inputs["sadness"],
                inputs["anger"],
                inputs["stress"],
                inputs["energy"],
                inputs["calmness"],
                analysis_result["emotion_score"],
                analysis_result["detected_emotion"],
                analysis_result["explanation"],
                json.dumps(fuzzy_details),
                json.dumps(recommended_songs),
                created_at,
            ),
        )
        conn.commit()
        return cursor.lastrowid


def get_analysis_by_id(analysis_id):
    """Fetch a single saved analysis record by ID."""
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM emotion_history WHERE id = ?", (analysis_id,)
        ).fetchone()
    return _row_to_dict(row)


def get_latest_analysis():
    """Fetch the most recent saved emotion analysis record."""
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM emotion_history ORDER BY id DESC LIMIT 1"
        ).fetchone()
    return _row_to_dict(row)


def get_all_history(limit=None):
    """Fetch all saved emotion analyses ordered newest first."""
    query = "SELECT * FROM emotion_history ORDER BY id DESC"
    params = ()
    if limit is not None:
        query += " LIMIT ?"
        params = (int(limit),)

    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()
    return [_row_to_dict(r) for r in rows]


def delete_history_entry(analysis_id):
    """Delete a specific history entry by ID."""
    with get_connection() as conn:
        conn.execute("DELETE FROM emotion_history WHERE id = ?", (analysis_id,))
        conn.commit()


def clear_history():
    """Delete all saved history records."""
    with get_connection() as conn:
        conn.execute("DELETE FROM emotion_history")
        conn.commit()


def get_dashboard_stats():
    """Compute aggregate analytics for the Dashboard view."""
    history = get_all_history()
    total_analyses = len(history)

    if total_analyses == 0:
        return {
            "total_analyses": 0,
            "most_frequent_emotion": "No Data Yet",
            "most_frequent_count": 0,
            "total_recommended_songs": 0,
            "average_score": 0.0,
            "emotion_distribution": {},
            "score_trend": [],
            "recent_recommendations": [],
        }

    emotion_counts = Counter(item["detected_emotion"] for item in history)
    most_frequent_emotion, most_frequent_count = emotion_counts.most_common(1)[0]
    total_recommended_songs = sum(len(item["recommended_songs"]) for item in history)
    average_score = round(
        sum(item["emotion_score"] for item in history) / total_analyses, 1
    )

    # Trend ordered chronologically (oldest -> newest, last 12 entries)
    chronological = list(reversed(history[:12]))
    score_trend = [
        {
            "id": item["id"],
            "label": item["created_at"][5:16],  # MM-DD HH:MM
            "score": item["emotion_score"],
            "emotion": item["detected_emotion"],
        }
        for item in chronological
    ]

    return {
        "total_analyses": total_analyses,
        "most_frequent_emotion": most_frequent_emotion,
        "most_frequent_count": most_frequent_count,
        "total_recommended_songs": total_recommended_songs,
        "average_score": average_score,
        "emotion_distribution": dict(emotion_counts),
        "score_trend": score_trend,
        "recent_recommendations": history[:5],
    }
