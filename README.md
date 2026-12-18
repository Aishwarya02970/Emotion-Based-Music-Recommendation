
# EMOTION-BASED MUSIC RECOMMENDATION SYSTEM USING FUZZY LOGIC

A complete, responsive, full-stack Soft Computing web application built with **Python Flask**, **scikit-fuzzy (`skfuzzy`)**, **SQLite**, and modern **HTML5 / CSS3 / JavaScript** that analyzes human emotions using a **Mamdani Fuzzy Inference System** and recommends personalized music with built-in playable audio previews.

---

## 1. Project Introduction

Music strongly influences human mood, stress regulation, focus, and emotional well-being. Traditional music recommendation systems rely mostly on static playlists, listening history, or rigid threshold rules that fail to capture the ambiguity of human feelings. For instance, a listener can simultaneously feel *moderately happy*, *slightly stressed*, and *highly energetic*.

**MoodPulse** demonstrates the practical application of **Fuzzy Logic (Soft Computing)** to model imprecise emotional states. Users express six emotional parameters on continuous scales (`0–10`), which are fuzzified into linguistic variables, evaluated against Mamdani IF-THEN rules, aggregated, and defuzzified via the **Centroid (Center of Gravity)** method to compute an **Emotion Score (`0–100`)**, classify the emotional state, and recommend tailored songs.

---

## 2. Problem Statement

Conventional music players require manual playlist searching or rely on crisp conditional logic (e.g., `if happiness > 7: Happy`), which introduces abrupt boundary jumps and ignores overlapping emotional dimensions such as calmness, stress, anger, and energy. There is a need for an intelligent, transparent, locally runnable system that handles continuous, uncertain emotional inputs gracefully and maps them to suitable musical moods.

---

## 3. Objectives

- Capture six continuous emotional parameters (`Happiness`, `Sadness`, `Anger`, `Stress`, `Energy Level`, `Calmness`) from `0` to `10` through an interactive UI.
- Implement an authentic **Mamdani Fuzzy Inference System** using `scikit-fuzzy` with triangular and trapezoidal membership functions.
- Evaluate fuzzy IF-THEN rules, aggregate consequents, and compute a crisp **Emotion Score (`0–100`)** using **Centroid Defuzzification**.
- Classify the emotional state into `Happy`, `Sad`, `Angry`, `Stressed`, `Relaxed`, `Energetic`, or `Neutral`.
- Visualize fuzzification degrees, membership curves, fired rules, and the centroid defuzzification curve.
- Recommend songs from a curated 42-track multi-language dataset with live filters (`Language`, `Genre`, `Mood`) and playable royalty-free audio previews.
- Persist every emotion evaluation and recommendation list in **SQLite** and summarize trends on an interactive **Analytics Dashboard**.

---

## 4. Existing System

- **Manual Selection:** Users browse folders, genres, or mood tags manually, which is time-consuming when distressed or undecided.
- **Crisp Rule / Binary Threshold Systems:** Rigid `if/else` cutoffs misclassify borderline feelings (e.g., `4.9` vs `5.1`) and cannot blend conflicting emotional indicators.
- **Opaque Cloud Recommenders:** Collaborative filtering engines require massive user interaction logs, external APIs, and offer no interpretability into *why* a mood was inferred.

---

## 5. Proposed System

The proposed system replaces rigid thresholds with a **Mamdani Fuzzy Logic Controller**:
- Smoothly blends overlapping `Low`, `Medium`, and `High` linguistic sets across six emotional inputs.
- Guarantees full domain coverage using **33 structured IF-THEN rules** with zero sparse-rule gaps.
- Produces an interpretable **Emotion Score (`0–100`)**, transparent rule activation strengths, and visual membership plots.
- Recommends songs mapped to the detected emotion with instant filtering across **English, Hindi, Kannada, and Telugu** tracks and **6 genres** (`Pop`, `Classical`, `Instrumental`, `Rock`, `Jazz`, `Acoustic`).
- Generates looping royalty-free melodic `.wav` previews locally via NumPy synthesis so every **Play** button works out of the box without external API keys or copyrighted audio.

---

## 6. Technologies Used

| Layer | Technology |
|---|---|
| **Backend Web Framework** | Python, Flask |
| **Soft Computing Engine** | `scikit-fuzzy` (`skfuzzy`), `numpy`, `scipy` |
| **Database** | SQLite (`sqlite3`) |
| **Frontend** | HTML5, CSS3 (Dark Glassmorphism Theme), Vanilla JavaScript |
| **Data Visualization** | Custom Responsive SVG Charts (Membership Curves, Centroid Area, Dashboard Analytics) |
| **Dataset** | CSV (`dataset/songs.csv` — 42 curated sample songs) |
| **Audio Preview Engine** | Local NumPy + `wave` PCM WAV Synthesizer (`/audio/<song_id>`) |

---

## 7. Fuzzy Logic Architecture

The fuzzy inference engine in [`fuzzy_logic.py`](fuzzy_logic.py) follows the classic four-stage **Mamdani Fuzzy Inference System**:

```
[6 Crisp Inputs (0–10)]
        │
        ▼
┌───────────────────────┐
│   1. Fuzzification    │  trapmf / trimf → μ_Low, μ_Medium, μ_High
└───────────────────────┘
        │
        ▼
┌───────────────────────┐
│  2. Rule Evaluation   │  33 Mamdani IF-THEN Rules (MIN operator for AND)
└───────────────────────┘
        │
        ▼
┌───────────────────────┐
│    3. Aggregation     │  Combine activated output sets (MAX operator)
└───────────────────────┘
        │
        ▼
┌───────────────────────┐
│  4. Defuzzification   │  Centroid (Center of Gravity) → Emotion Score (0–100)
└───────────────────────┘
        │
        ▼
[Emotion Classification (7 States) → Music Recommendation + SQLite History]
```

---

## 8. Membership Functions

### Input Linguistic Variables (Universe: `[0, 10]`)
Defined identically for `Happiness`, `Sadness`, `Anger`, `Stress`, `Energy`, and `Calmness`:
- **Low** (`trapmf`): `[0.0, 0.0, 2.0, 4.5]`
- **Medium** (`trimf`): `[2.5, 5.0, 7.5]`
- **High** (`trapmf`): `[5.5, 8.0, 10.0, 10.0]`

### Output Linguistic Variable: `Emotion Score` (Universe: `[0, 100]`)
- **Low** (`trapmf`): `[0.0, 0.0, 20.0, 42.0]`
- **Medium** (`trimf`): `[30.0, 50.0, 70.0]`
- **High** (`trapmf`): `[58.0, 80.0, 100.0, 100.0]`

---

## 9. Fuzzy IF-THEN Rules

Core rules implemented alongside extended domain-coverage rules (33 rules total in `FUZZY_RULES_SPEC`):

- **Rule 1:** IF `Happiness` is High AND `Sadness` is Low AND `Energy` is High THEN `Emotion Score` is High.
- **Rule 2:** IF `Sadness` is High AND `Happiness` is Low THEN `Emotion Score` is Low.
- **Rule 3:** IF `Anger` is High AND `Stress` is High THEN `Emotion Score` is Low.
- **Rule 4:** IF `Calmness` is High AND `Stress` is Low THEN `Emotion Score` is Medium.
- **Rule 5:** IF `Happiness` is Medium AND `Energy` is Medium THEN `Emotion Score` is Medium.
- **Rule 6:** IF `Happiness` is High AND `Calmness` is High AND `Stress` is Low THEN `Emotion Score` is High.
- **Rule 8:** IF `Energy` is High AND `Stress` is Low AND `Sadness` is Low THEN `Emotion Score` is High.
- **Rule 10:** IF `Stress` is High AND `Calmness` is Low THEN `Emotion Score` is Low.
- **Rule 11:** IF `Anger` is High AND `Calmness` is Low THEN `Emotion Score` is Low.
- **Rule 19:** IF `Energy` is High AND `Happiness` is Medium AND `Stress` is Low THEN `Emotion Score` is High.
- *(Plus rules 12–18 and 20–33 ensuring complete, gap-free evaluation across every possible slider combination.)*

### Emotion-to-Music Mapping

| Detected Emotion | Recommended Musical Moods |
|---|---|
| **Happy** | Happy, Upbeat, Pop |
| **Sad** | Calm, Soothing, Motivational |
| **Angry** | Relaxing, Instrumental |
| **Stressed** | Meditation, Peaceful, Soft |
| **Relaxed** | Ambient, Acoustic |
| **Energetic** | Dance, Workout, Upbeat |
| **Neutral** | Soft Pop, Balanced |

---

## 10. System Workflow

1. **Home Page (`/`):** Introduces the project, architecture, fuzzy rules, and emotion-to-music mappings.
2. **Emotion Input (`/emotion-input`):** User adjusts six sliders (`0–10`) or clicks quick presets and submits **Analyze My Emotion**.
3. **Backend Fuzzy Inference (`POST /analyze`):** `app.py` validates inputs, runs `analyze_emotion()` via `scikit-fuzzy`, queries matching songs from `dataset/songs.csv`, and saves the record to `emotion_music.db`.
4. **Result Page (`/result/<id>`):** Displays detected emotion, emoji, fuzzy score (`0–100`), explanation, membership degree table, interactive input MF curve, Mamdani Centroid aggregation curve, and fired rules.
5. **Recommendations (`/recommendations`):** Shows responsive song cards with live **Language**, **Genre**, and **Mood** filters and a sticky bottom audio player.
6. **Dashboard (`/dashboard`) & History (`/history`):** Displays KPIs, distribution/trend charts, and full persistent SQLite logs with delete/clear actions.

---

## 11. Project Structure

```text
emotion_music_recommendation/
│
├── app.py                  # Flask application, routes, validation, WAV preview synthesizer
├── fuzzy_logic.py          # scikit-fuzzy Mamdani FIS, MFs, 33 rules, emotion classifier
├── recommendation.py       # CSV song loader, emotion mapping, Language/Genre/Mood filters
├── database.py             # SQLite initialization, history CRUD, dashboard aggregations
├── requirements.txt        # Python package dependencies
│
├── dataset/
│   └── songs.csv           # 42 royalty-free sample songs (English, Hindi, Kannada, Telugu)
│
├── templates/
│   ├── base.html           # Shared responsive layout, navbar, sticky audio player
│   ├── index.html          # Home page
│   ├── emotion_input.html  # 6-slider emotion input form + presets
│   ├── result.html         # Fuzzy analysis result & SVG membership/centroid charts
│   ├── recommendations.html# Filterable music cards
│   ├── dashboard.html      # Aggregate analytics & charts
│   └── history.html        # Saved SQLite history records
│
├── static/
│   ├── css/
│   │   └── style.css       # Dark theme with purple/blue/pink gradients
│   ├── js/
│   │   └── script.js       # Slider UI, SVG chart engine, sticky audio player, live filters
│   └── images/
│       ├── logo.svg
│       └── music_wave_bg.svg
│
└── README.md
```

---

## 12. Installation Instructions

1. **Navigate to the project directory:**
   ```bash
   cd emotion_music_recommendation
   ```

2. **Create and activate a virtual environment (recommended):**
   ```bash
   # Windows (PowerShell / CMD)
   python -m venv venv
   venv\Scripts\activate

   # macOS / Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install required dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

---

## 13. Execution Steps

1. Start the Flask development server:
   ```bash
   python app.py
   ```
2. Open a web browser and visit:
   ```
   http://127.0.0.1:5000
   ```
3. Click **Start Recommendation**, adjust the 6 emotional sliders (or select a preset like *Joyful*, *Overwhelmed*, or *Serene*), and click **Analyze My Emotion**.
4. Inspect the fuzzy membership charts and Centroid score on the Result page, then click **View Recommended Songs** to filter and play tracks.

---

## 14. Expected Output

- **Joyful Input (`Happiness=9, Sadness=1, Anger=0.5, Stress=1, Energy=8, Calmness=6.5`):**
  - Fuzzy Emotion Score: ~`80–86 / 100`
  - Detected Emotion: **Happy 😊**
  - Recommended Music: *Happy / Upbeat / Pop* tracks (e.g., *Sunlit Horizon*, *Khushiyon Ki Leher*, *Belakina Haadu*, *Ananda Tarangam*).
- **Overwhelmed Input (`Happiness=2, Sadness=3.5, Anger=4, Stress=9, Energy=4, Calmness=1.5`):**
  - Fuzzy Emotion Score: ~`18–25 / 100`
  - Detected Emotion: **Stressed 😰**
  - Recommended Music: *Meditation / Peaceful / Soft* tracks (e.g., *Lotus Pond Dawn*, *Whispering Pines*, *Dhyana Taranga*).
- **Database & Dashboard:** Every submitted analysis is automatically recorded in `emotion_music.db` and immediately reflected on `/history` and `/dashboard`.


