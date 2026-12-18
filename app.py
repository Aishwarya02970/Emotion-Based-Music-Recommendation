"""
Main Flask Application for:
EMOTION-BASED MUSIC RECOMMENDATION SYSTEM USING FUZZY LOGIC
"""

import io
import os
import wave
from functools import lru_cache
import numpy as np
from flask import (
    Flask,
    Response,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from database import (
    clear_history,
    delete_history_entry,
    get_all_history,
    get_analysis_by_id,
    get_dashboard_stats,
    get_latest_analysis,
    init_db,
    save_analysis,
)
from fuzzy_logic import (
    EMOTION_METADATA,
    FUZZY_RULES_SPEC,
    INPUT_MF_PARAMS,
    INPUT_VARIABLES,
    OUTPUT_MF_PARAMS,
    analyze_emotion,
)
from recommendation import (
    EMOTION_RECOMMENDATION_MAP,
    SUPPORTED_GENRES,
    SUPPORTED_LANGUAGES,
    get_all_moods,
    get_recommendations,
    get_song_by_id,
    load_songs,
)

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "fuzzy-emotion-music-secret-2026")

# Ensure SQLite database exists on startup
init_db()


@app.context_processor
def inject_globals():
    """Make shared metadata available to all templates."""
    return {
        "emotion_metadata": EMOTION_METADATA,
        "recommendation_map": EMOTION_RECOMMENDATION_MAP,
        "supported_languages": SUPPORTED_LANGUAGES,
        "supported_genres": SUPPORTED_GENRES,
    }


def _parse_emotion_inputs(form_data):
    """Validate and parse the 6 crisp emotion slider values (0.0 to 10.0)."""
    parsed = {}
    errors = []
    for field in INPUT_VARIABLES:
        raw_val = form_data.get(field)
        if raw_val is None or str(raw_val).strip() == "":
            errors.append(f"'{field.capitalize()}' is required.")
            continue
        try:
            num_val = float(raw_val)
        except (TypeError, ValueError):
            errors.append(f"'{field.capitalize()}' must be a valid number.")
            continue
        if not (0.0 <= num_val <= 10.0):
            errors.append(f"'{field.capitalize()}' must be between 0 and 10.")
            continue
        parsed[field] = round(num_val, 2)
    return parsed, errors


@lru_cache(maxsize=64)
def _synthesize_song_wav(song_id, mood, genre):
    """
    Generate a clean, royalty-free, looping 10-second melodic WAV audio preview
    tailored to the song's mood, genre, and ID using pure NumPy synthesis.
    """
    sample_rate = 22050
    duration = 10.0
    t = np.linspace(0.0, duration, int(sample_rate * duration), endpoint=False)

    # Mood-based chord progressions & tempo
    mood_key = (mood or "Balanced").lower()
    rng = np.random.default_rng(seed=int(song_id) * 131)

    if mood_key in {"happy", "upbeat", "dance", "workout"}:
        # Bright major progression (C - G - Am - F) at faster arpeggio pulse
        chords = [
            [261.63, 329.63, 392.00, 523.25],
            [196.00, 246.94, 293.66, 392.00],
            [220.00, 261.63, 329.63, 440.00],
            [174.61, 220.00, 261.63, 349.23],
        ]
        step_sec = 0.25 if mood_key in {"dance", "workout"} else 0.35
        bright = 0.35
    elif mood_key in {"meditation", "peaceful", "ambient"}:
        # Lush open 9th / suspended harmonic pads
        chords = [
            [130.81, 196.00, 246.94, 293.66],
            [146.83, 220.00, 261.63, 329.63],
            [110.00, 164.81, 246.94, 329.63],
            [130.81, 196.00, 261.63, 392.00],
        ]
        step_sec = 1.25
        bright = 0.12
    elif mood_key in {"calm", "soothing", "relaxing", "soft", "acoustic"}:
        # Gentle warm acoustic / piano progression
        chords = [
            [220.00, 261.63, 329.63, 392.00],
            [174.61, 220.00, 261.63, 329.63],
            [130.81, 196.00, 246.94, 329.63],
            [196.00, 246.94, 293.66, 349.23],
        ]
        step_sec = 0.625
        bright = 0.18
    else:
        # Motivational / Soft Pop / Balanced / Instrumental
        chords = [
            [261.63, 329.63, 392.00, 493.88],
            [220.00, 261.63, 329.63, 392.00],
            [174.61, 220.00, 261.63, 349.23],
            [196.00, 246.94, 293.66, 392.00],
        ]
        step_sec = 0.5
        bright = 0.24

    # Slight pitch transposition per song_id so each track sounds distinct
    semitone_shift = (int(song_id) % 5) - 2
    pitch_factor = 2.0 ** (semitone_shift / 12.0)

    signal = np.zeros_like(t)
    total_steps = int(duration / step_sec)

    for step in range(total_steps):
        start_idx = int(step * step_sec * sample_rate)
        end_idx = min(len(t), int((step + 1) * step_sec * sample_rate))
        if end_idx <= start_idx:
            continue

        seg_t = t[start_idx:end_idx] - t[start_idx]
        chord = chords[(step // 4) % len(chords)]
        note_freq = chord[step % len(chord)] * pitch_factor
        root_freq = chord[0] * 0.5 * pitch_factor

        # Smooth pluck/bell envelope
        attack = np.minimum(1.0, seg_t / 0.02)
        decay = np.exp(-seg_t * (2.6 if step_sec < 0.6 else 1.2))
        env = attack * decay

        # Melody voice + soft pad root
        melody = (
            np.sin(2 * np.pi * note_freq * seg_t)
            + bright * np.sin(2 * np.pi * (note_freq * 2.0) * seg_t)
            + 0.08 * np.sin(2 * np.pi * (note_freq * 3.0) * seg_t)
        )
        pad = 0.45 * np.sin(2 * np.pi * root_freq * seg_t) * np.minimum(1.0, seg_t / 0.05)

        # Subtle genre flavor
        if (genre or "").lower() == "rock":
            melody = np.tanh(melody * 1.35)
        elif (genre or "").lower() == "jazz":
            seventh = chord[-1] * 1.122 * pitch_factor
            pad += 0.18 * np.sin(2 * np.pi * seventh * seg_t) * env

        signal[start_idx:end_idx] += (0.55 * melody * env) + (0.35 * pad)

    # Gentle shimmer layer unique to track
    shimmer_freq = float(rng.choice([523.25, 587.33, 659.25])) * pitch_factor
    signal += 0.04 * np.sin(2 * np.pi * shimmer_freq * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.25 * t))

    # Smooth fade-in and fade-out at track boundaries for seamless looping
    fade_samples = int(0.15 * sample_rate)
    signal[:fade_samples] *= np.linspace(0.0, 1.0, fade_samples)
    signal[-fade_samples:] *= np.linspace(1.0, 0.0, fade_samples)

    # Normalize safely to 16-bit PCM
    max_amp = np.max(np.abs(signal))
    if max_amp > 0:
        signal = signal / max_amp * 0.82
    pcm = (signal * 32767).astype(np.int16)

    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm.tobytes())

    return buffer.getvalue()


@app.route("/")
def index():
    """Home page introducing the Fuzzy Logic Emotion Music Recommendation System."""
    stats = get_dashboard_stats()
    total_songs = len(load_songs())
    return render_template(
        "index.html",
        stats=stats,
        total_songs=total_songs,
        total_rules=len(FUZZY_RULES_SPEC),
        core_rules=FUZZY_RULES_SPEC[:5],
    )


@app.route("/emotion-input", methods=["GET"])
def emotion_input():
    """Render the interactive 6-slider emotion input page."""
    defaults = {
        "happiness": 7.0,
        "sadness": 1.5,
        "anger": 1.0,
        "stress": 2.0,
        "energy": 7.5,
        "calmness": 6.0,
    }
    return render_template("emotion_input.html", values=defaults)


@app.route("/analyze", methods=["POST"])
def analyze():
    """Validate inputs, run scikit-fuzzy Mamdani inference, save to SQLite, show result."""
    parsed, errors = _parse_emotion_inputs(request.form)
    if errors:
        for err in errors:
            flash(err, "error")
        preserved = {
            k: request.form.get(k, 5.0) for k in INPUT_VARIABLES
        }
        return render_template("emotion_input.html", values=preserved), 400

    result = analyze_emotion(
        happiness=parsed["happiness"],
        sadness=parsed["sadness"],
        anger=parsed["anger"],
        stress=parsed["stress"],
        energy=parsed["energy"],
        calmness=parsed["calmness"],
    )

    recommended_songs = get_recommendations(emotion=result["detected_emotion"])
    analysis_id = save_analysis(result, recommended_songs)
    session["last_analysis_id"] = analysis_id

    return redirect(url_for("result", analysis_id=analysis_id))


@app.route("/result")
@app.route("/result/<int:analysis_id>")
def result(analysis_id=None):
    """Display Fuzzy Emotion Analysis Result & Membership Visualizations."""
    record = None
    if analysis_id is not None:
        record = get_analysis_by_id(analysis_id)
    elif session.get("last_analysis_id"):
        record = get_analysis_by_id(session["last_analysis_id"])

    if record is None:
        record = get_latest_analysis()

    if record is None:
        flash("Please analyze your emotion first to view fuzzy inference results.", "info")
        return redirect(url_for("emotion_input"))

    return render_template(
        "result.html",
        record=record,
        input_mf_params=INPUT_MF_PARAMS,
        output_mf_params=OUTPUT_MF_PARAMS,
        input_variables=INPUT_VARIABLES,
    )


@app.route("/recommendations")
def recommendations():
    """Display recommended music cards with Language, Genre, and Mood filters."""
    analysis_id = request.args.get("analysis_id", type=int)
    selected_emotion = request.args.get("emotion")
    language = request.args.get("language", "All")
    genre = request.args.get("genre", "All")
    mood = request.args.get("mood", "All")

    active_analysis = None
    if analysis_id:
        active_analysis = get_analysis_by_id(analysis_id)
    elif session.get("last_analysis_id"):
        active_analysis = get_analysis_by_id(session["last_analysis_id"])
    else:
        active_analysis = get_latest_analysis()

    if not selected_emotion:
        selected_emotion = (
            active_analysis["detected_emotion"] if active_analysis else "All"
        )

    songs = get_recommendations(
        emotion=selected_emotion,
        language=language,
        genre=genre,
        mood=mood,
    )

    return render_template(
        "recommendations.html",
        songs=songs,
        active_analysis=active_analysis,
        selected_emotion=selected_emotion,
        selected_language=language,
        selected_genre=genre,
        selected_mood=mood,
        all_moods=get_all_moods(),
        all_emotions=list(EMOTION_RECOMMENDATION_MAP.keys()),
    )


@app.route("/api/recommendations")
def api_recommendations():
    """JSON endpoint for live client-side filtering of song recommendations."""
    emotion = request.args.get("emotion", "All")
    language = request.args.get("language", "All")
    genre = request.args.get("genre", "All")
    mood = request.args.get("mood", "All")

    songs = get_recommendations(
        emotion=emotion,
        language=language,
        genre=genre,
        mood=mood,
    )
    return jsonify({"count": len(songs), "songs": songs})


@app.route("/history")
def history():
    """Display SQLite user history of previous emotion analyses & recommendations."""
    records = get_all_history()
    return render_template("history.html", records=records)


@app.route("/history/delete/<int:analysis_id>", methods=["POST"])
def history_delete(analysis_id):
    """Delete a single record from SQLite history."""
    delete_history_entry(analysis_id)
    if session.get("last_analysis_id") == analysis_id:
        session.pop("last_analysis_id", None)
    flash("History entry removed.", "info")
    return redirect(url_for("history"))


@app.route("/history/clear", methods=["POST"])
def history_clear():
    """Clear all records from SQLite history."""
    clear_history()
    session.pop("last_analysis_id", None)
    flash("All emotion history cleared.", "info")
    return redirect(url_for("history"))


@app.route("/dashboard")
def dashboard():
    """Analytics dashboard displaying aggregate statistics and charts."""
    stats = get_dashboard_stats()
    return render_template("dashboard.html", stats=stats)


@app.route("/audio/<int:song_id>")
def stream_audio(song_id):
    """Serve synthesized royalty-free WAV preview for the requested song."""
    song = get_song_by_id(song_id)
    if song is None:
        return jsonify({"error": "Song not found"}), 404

    wav_bytes = _synthesize_song_wav(song["song_id"], song["mood"], song["genre"])
    return Response(
        wav_bytes,
        mimetype="audio/wav",
        headers={
            "Content-Length": str(len(wav_bytes)),
            "Cache-Control": "public, max-age=3600",
        },
    )


@app.errorhandler(404)
def page_not_found(err):
    """Friendly 404 page."""
    if request.path.startswith("/api/"):
        return jsonify({"error": "Resource not found"}), 404
    flash("The page you requested could not be found.", "error")
    return redirect(url_for("index"))


@app.errorhandler(500)
def internal_error(err):
    """Friendly 500 error handler."""
    if request.path.startswith("/api/"):
        return jsonify({"error": "Internal server error"}), 500
    flash("An unexpected error occurred. Please try again.", "error")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
