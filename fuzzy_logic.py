"""
Fuzzy Logic Emotion Analysis Engine using scikit-fuzzy (Mamdani FIS).

Defines 6 emotional input linguistic variables (0-10), 1 output variable
(Emotion Score 0-100), triangular/trapezoidal membership functions,
33 fuzzy IF-THEN rules covering the full input space, Mamdani inference,
and Centroid defuzzification.
"""

import operator
from functools import reduce
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl

# Universe of discourse for inputs (0 to 10) and output (0 to 100)
INPUT_UNIVERSE = np.arange(0.0, 10.1, 0.1)
OUTPUT_UNIVERSE = np.arange(0.0, 101.0, 1.0)

INPUT_VARIABLES = [
    "happiness",
    "sadness",
    "anger",
    "stress",
    "energy",
    "calmness",
]

# Metadata for UI presentation per detected emotion
EMOTION_METADATA = {
    "Happy": {
        "emoji": "😊",
        "icon": "sun",
        "color": "#f59e0b",
        "gradient": "linear-gradient(135deg, #f59e0b, #ec4899)",
        "tagline": "Bright, joyful, and uplifted",
    },
    "Sad": {
        "emoji": "😢",
        "icon": "cloud-rain",
        "color": "#6366f1",
        "gradient": "linear-gradient(135deg, #3b82f6, #6366f1)",
        "tagline": "Reflective, low-spirited, seeking comfort",
    },
    "Angry": {
        "emoji": "😠",
        "icon": "flame",
        "color": "#ef4444",
        "gradient": "linear-gradient(135deg, #ef4444, #f97316)",
        "tagline": "Intense frustration, needing release",
    },
    "Stressed": {
        "emoji": "😰",
        "icon": "activity",
        "color": "#f97316",
        "gradient": "linear-gradient(135deg, #f97316, #ec4899)",
        "tagline": "Overwhelmed and tense, needing calm",
    },
    "Relaxed": {
        "emoji": "😌",
        "icon": "feather",
        "color": "#10b981",
        "gradient": "linear-gradient(135deg, #10b981, #3b82f6)",
        "tagline": "Peaceful, grounded, and at ease",
    },
    "Energetic": {
        "emoji": "⚡",
        "icon": "zap",
        "color": "#d946ef",
        "gradient": "linear-gradient(135deg, #8b5cf6, #ec4899)",
        "tagline": "High vitality, motivated, ready to move",
    },
    "Neutral": {
        "emoji": "😐",
        "icon": "compass",
        "color": "#8b5cf6",
        "gradient": "linear-gradient(135deg, #6366f1, #8b5cf6)",
        "tagline": "Balanced, steady, and composed",
    },
}

# Membership function parameter definitions (triangular & trapezoidal)
INPUT_MF_PARAMS = {
    "low": ("trapmf", [0.0, 0.0, 2.0, 4.5]),
    "medium": ("trimf", [2.5, 5.0, 7.5]),
    "high": ("trapmf", [5.5, 8.0, 10.0, 10.0]),
}

OUTPUT_MF_PARAMS = {
    "low": ("trapmf", [0.0, 0.0, 20.0, 42.0]),
    "medium": ("trimf", [30.0, 50.0, 70.0]),
    "high": ("trapmf", [58.0, 80.0, 100.0, 100.0]),
}

# Fuzzy IF-THEN Rule Base (Rules 1-5 match core specification; 6-33 cover full domain)
FUZZY_RULES_SPEC = [
    {
        "id": "Rule 1",
        "conditions": [("happiness", "high"), ("sadness", "low"), ("energy", "high")],
        "consequent": "high",
        "label": "IF Happiness is High AND Sadness is Low AND Energy is High THEN Emotion Score is High",
    },
    {
        "id": "Rule 2",
        "conditions": [("sadness", "high"), ("happiness", "low")],
        "consequent": "low",
        "label": "IF Sadness is High AND Happiness is Low THEN Emotion Score is Low",
    },
    {
        "id": "Rule 3",
        "conditions": [("anger", "high"), ("stress", "high")],
        "consequent": "low",
        "label": "IF Anger is High AND Stress is High THEN Emotion Score is Low",
    },
    {
        "id": "Rule 4",
        "conditions": [("calmness", "high"), ("stress", "low")],
        "consequent": "medium",
        "label": "IF Calmness is High AND Stress is Low THEN Emotion Score is Medium",
    },
    {
        "id": "Rule 5",
        "conditions": [("happiness", "medium"), ("energy", "medium")],
        "consequent": "medium",
        "label": "IF Happiness is Medium AND Energy is Medium THEN Emotion Score is Medium",
    },
    {
        "id": "Rule 6",
        "conditions": [("happiness", "high"), ("calmness", "high"), ("stress", "low")],
        "consequent": "high",
        "label": "IF Happiness is High AND Calmness is High AND Stress is Low THEN Emotion Score is High",
    },
    {
        "id": "Rule 7",
        "conditions": [("happiness", "high"), ("anger", "low"), ("stress", "low")],
        "consequent": "high",
        "label": "IF Happiness is High AND Anger is Low AND Stress is Low THEN Emotion Score is High",
    },
    {
        "id": "Rule 8",
        "conditions": [("energy", "high"), ("stress", "low"), ("sadness", "low")],
        "consequent": "high",
        "label": "IF Energy is High AND Stress is Low AND Sadness is Low THEN Emotion Score is High",
    },
    {
        "id": "Rule 9",
        "conditions": [("sadness", "high"), ("energy", "low")],
        "consequent": "low",
        "label": "IF Sadness is High AND Energy is Low THEN Emotion Score is Low",
    },
    {
        "id": "Rule 10",
        "conditions": [("stress", "high"), ("calmness", "low")],
        "consequent": "low",
        "label": "IF Stress is High AND Calmness is Low THEN Emotion Score is Low",
    },
    {
        "id": "Rule 11",
        "conditions": [("anger", "high"), ("calmness", "low")],
        "consequent": "low",
        "label": "IF Anger is High AND Calmness is Low THEN Emotion Score is Low",
    },
    {
        "id": "Rule 12",
        "conditions": [("sadness", "medium"), ("stress", "high")],
        "consequent": "low",
        "label": "IF Sadness is Medium AND Stress is High THEN Emotion Score is Low",
    },
    {
        "id": "Rule 13",
        "conditions": [("anger", "medium"), ("stress", "medium"), ("happiness", "low")],
        "consequent": "low",
        "label": "IF Anger is Medium AND Stress is Medium AND Happiness is Low THEN Emotion Score is Low",
    },
    {
        "id": "Rule 14",
        "conditions": [("calmness", "high"), ("happiness", "medium")],
        "consequent": "medium",
        "label": "IF Calmness is High AND Happiness is Medium THEN Emotion Score is Medium",
    },
    {
        "id": "Rule 15",
        "conditions": [("calmness", "medium"), ("stress", "low"), ("anger", "low")],
        "consequent": "medium",
        "label": "IF Calmness is Medium AND Stress is Low AND Anger is Low THEN Emotion Score is Medium",
    },
    {
        "id": "Rule 16",
        "conditions": [("happiness", "medium"), ("sadness", "low"), ("anger", "low")],
        "consequent": "medium",
        "label": "IF Happiness is Medium AND Sadness is Low AND Anger is Low THEN Emotion Score is Medium",
    },
    {
        "id": "Rule 17",
        "conditions": [("happiness", "low"), ("sadness", "low"), ("anger", "low"), ("stress", "low")],
        "consequent": "medium",
        "label": "IF Happiness is Low AND Sadness is Low AND Anger is Low AND Stress is Low THEN Emotion Score is Medium",
    },
    {
        "id": "Rule 18",
        "conditions": [("happiness", "high"), ("sadness", "medium"), ("energy", "medium")],
        "consequent": "medium",
        "label": "IF Happiness is High AND Sadness is Medium AND Energy is Medium THEN Emotion Score is Medium",
    },
    {
        "id": "Rule 19",
        "conditions": [("energy", "high"), ("happiness", "medium"), ("stress", "low")],
        "consequent": "high",
        "label": "IF Energy is High AND Happiness is Medium AND Stress is Low THEN Emotion Score is High",
    },
    {
        "id": "Rule 20",
        "conditions": [("calmness", "low"), ("energy", "low"), ("happiness", "low")],
        "consequent": "low",
        "label": "IF Calmness is Low AND Energy is Low AND Happiness is Low THEN Emotion Score is Low",
    },
    {
        "id": "Rule 21",
        "conditions": [("happiness", "high"), ("anger", "high")],
        "consequent": "medium",
        "label": "IF Happiness is High AND Anger is High THEN Emotion Score is Medium",
    },
    {
        "id": "Rule 22",
        "conditions": [("happiness", "high"), ("stress", "high")],
        "consequent": "medium",
        "label": "IF Happiness is High AND Stress is High THEN Emotion Score is Medium",
    },
    {
        "id": "Rule 23",
        "conditions": [("happiness", "high"), ("sadness", "high")],
        "consequent": "medium",
        "label": "IF Happiness is High AND Sadness is High THEN Emotion Score is Medium",
    },
    {
        "id": "Rule 24",
        "conditions": [("happiness", "high"), ("anger", "medium")],
        "consequent": "medium",
        "label": "IF Happiness is High AND Anger is Medium THEN Emotion Score is Medium",
    },
    {
        "id": "Rule 25",
        "conditions": [("happiness", "high"), ("stress", "medium")],
        "consequent": "medium",
        "label": "IF Happiness is High AND Stress is Medium THEN Emotion Score is Medium",
    },
    {
        "id": "Rule 26",
        "conditions": [("happiness", "medium"), ("stress", "medium")],
        "consequent": "medium",
        "label": "IF Happiness is Medium AND Stress is Medium THEN Emotion Score is Medium",
    },
    {
        "id": "Rule 27",
        "conditions": [("happiness", "medium"), ("stress", "high")],
        "consequent": "low",
        "label": "IF Happiness is Medium AND Stress is High THEN Emotion Score is Low",
    },
    {
        "id": "Rule 28",
        "conditions": [("happiness", "medium"), ("stress", "low")],
        "consequent": "medium",
        "label": "IF Happiness is Medium AND Stress is Low THEN Emotion Score is Medium",
    },
    {
        "id": "Rule 29",
        "conditions": [("happiness", "low"), ("sadness", "medium")],
        "consequent": "low",
        "label": "IF Happiness is Low AND Sadness is Medium THEN Emotion Score is Low",
    },
    {
        "id": "Rule 30",
        "conditions": [("happiness", "low"), ("anger", "medium")],
        "consequent": "low",
        "label": "IF Happiness is Low AND Anger is Medium THEN Emotion Score is Low",
    },
    {
        "id": "Rule 31",
        "conditions": [("happiness", "low"), ("anger", "high")],
        "consequent": "low",
        "label": "IF Happiness is Low AND Anger is High THEN Emotion Score is Low",
    },
    {
        "id": "Rule 32",
        "conditions": [("happiness", "low"), ("stress", "medium")],
        "consequent": "low",
        "label": "IF Happiness is Low AND Stress is Medium THEN Emotion Score is Low",
    },
    {
        "id": "Rule 33",
        "conditions": [("happiness", "low"), ("stress", "high")],
        "consequent": "low",
        "label": "IF Happiness is Low AND Stress is High THEN Emotion Score is Low",
    },
]


def _build_mf_array(universe, mf_type, params):
    """Build a scikit-fuzzy membership array for the given universe and shape."""
    if mf_type == "trapmf":
        return fuzz.trapmf(universe, params)
    if mf_type == "trimf":
        return fuzz.trimf(universe, params)
    raise ValueError(f"Unsupported membership function type: {mf_type}")


def _build_fuzzy_system():
    """Construct the scikit-fuzzy Mamdani ControlSystem and precomputed MF arrays."""
    antecedents = {}
    input_mfs = {}

    for var_name in INPUT_VARIABLES:
        ant = ctrl.Antecedent(INPUT_UNIVERSE, var_name)
        input_mfs[var_name] = {}
        for term, (mf_type, params) in INPUT_MF_PARAMS.items():
            mf_array = _build_mf_array(INPUT_UNIVERSE, mf_type, params)
            ant[term] = mf_array
            input_mfs[var_name][term] = mf_array
        antecedents[var_name] = ant

    emotion_score = ctrl.Consequent(
        OUTPUT_UNIVERSE, "emotion_score", defuzzify_method="centroid"
    )
    output_mfs = {}
    for term, (mf_type, params) in OUTPUT_MF_PARAMS.items():
        mf_array = _build_mf_array(OUTPUT_UNIVERSE, mf_type, params)
        emotion_score[term] = mf_array
        output_mfs[term] = mf_array

    rules = []
    for spec in FUZZY_RULES_SPEC:
        ant_expr = reduce(
            operator.and_,
            [antecedents[var][term] for var, term in spec["conditions"]],
        )
        rules.append(ctrl.Rule(ant_expr, emotion_score[spec["consequent"]]))

    control_system = ctrl.ControlSystem(rules)
    return control_system, input_mfs, output_mfs


# Build ControlSystem once at module load; create fresh simulation per request
_CONTROL_SYSTEM, _INPUT_MFS, _OUTPUT_MFS = _build_fuzzy_system()


def _compute_memberships(inputs):
    """Fuzzify crisp 0-10 inputs into Low/Medium/High membership degrees."""
    memberships = {}
    for var_name in INPUT_VARIABLES:
        val = inputs[var_name]
        memberships[var_name] = {
            term: round(
                float(fuzz.interp_membership(INPUT_UNIVERSE, _INPUT_MFS[var_name][term], val)),
                4,
            )
            for term in ("low", "medium", "high")
        }
    return memberships


def _evaluate_rules_and_aggregate(memberships):
    """
    Evaluate all fuzzy IF-THEN rules and compute the Mamdani aggregated
    output membership curve for visualization alongside scikit-fuzzy's solver.
    """
    fired_rules = []
    aggregated = np.zeros_like(OUTPUT_UNIVERSE, dtype=float)

    for spec in FUZZY_RULES_SPEC:
        # Mamdani AND uses min operator across antecedent terms
        strength = min(memberships[var][term] for var, term in spec["conditions"])
        if strength > 0.0:
            fired_rules.append(
                {
                    "id": spec["id"],
                    "label": spec["label"],
                    "consequent": spec["consequent"].capitalize(),
                    "strength": round(float(strength), 4),
                }
            )
            activated_out = np.fmin(strength, _OUTPUT_MFS[spec["consequent"]])
            aggregated = np.fmax(aggregated, activated_out)

    fired_rules.sort(key=lambda r: r["strength"], reverse=True)
    return fired_rules, aggregated


def _classify_emotion(inputs, memberships, emotion_score):
    """
    Classify the user's emotional state into one of the 7 target categories
    using fuzzy membership degrees and the defuzzified Emotion Score.
    """
    m = memberships
    high_peaks = [
        m[var]["high"] for var in INPUT_VARIABLES
    ]

    # Neutral check: balanced/moderate inputs with mid-range score and no dominant peak
    if max(high_peaks) < 0.45 and 35.0 <= emotion_score <= 65.0:
        return "Neutral"

    # Compute fuzzy affinity scores for each distinct emotion state
    sad_affinity = (
        m["sadness"]["high"] * 1.0
        + m["sadness"]["medium"] * 0.45
        - m["happiness"]["high"] * 0.25
    )
    angry_affinity = (
        m["anger"]["high"] * 1.0
        + m["anger"]["medium"] * 0.45
        - m["calmness"]["high"] * 0.20
    )
    stressed_affinity = (
        m["stress"]["high"] * 1.0
        + m["stress"]["medium"] * 0.45
        - m["calmness"]["high"] * 0.25
    )

    happy_affinity = (
        m["happiness"]["high"] * 1.0
        + m["happiness"]["medium"] * 0.45
        + (0.15 if emotion_score >= 65.0 else 0.0)
        - m["sadness"]["high"] * 0.35
    )
    energetic_affinity = (
        m["energy"]["high"] * 1.0
        + m["energy"]["medium"] * 0.40
        + (0.10 if inputs["energy"] > inputs["happiness"] else 0.0)
        - m["calmness"]["high"] * 0.15
    )
    relaxed_affinity = (
        m["calmness"]["high"] * 1.0
        + m["calmness"]["medium"] * 0.40
        + m["stress"]["low"] * 0.25
        + m["anger"]["low"] * 0.15
        - m["stress"]["high"] * 0.50
    )

    negative_candidates = [
        ("Sad", sad_affinity, inputs["sadness"]),
        ("Angry", angry_affinity, inputs["anger"]),
        ("Stressed", stressed_affinity, inputs["stress"]),
    ]
    best_neg = max(negative_candidates, key=lambda item: (round(item[1], 4), item[2]))

    positive_candidates = [
        ("Happy", happy_affinity, inputs["happiness"]),
        ("Energetic", energetic_affinity, inputs["energy"]),
        ("Relaxed", relaxed_affinity, inputs["calmness"]),
    ]
    best_pos = max(positive_candidates, key=lambda item: (round(item[1], 4), item[2]))

    # Low emotion score or dominant negative fuzzy state -> pick strongest negative state
    if emotion_score < 42.0 or (best_neg[1] >= 0.55 and best_neg[1] > best_pos[1]):
        return best_neg[0]

    # Otherwise if a positive/calm/energetic state clearly registers, return it
    if best_pos[1] >= 0.45:
        return best_pos[0]

    return "Neutral"


def _build_explanation(detected_emotion, emotion_score, inputs, memberships, fired_rules):
    """Build a human-readable explanation grounded in the fuzzy inference output."""
    dominant_terms = []
    for var in INPUT_VARIABLES:
        best_term = max(memberships[var].items(), key=lambda kv: kv[1])
        if best_term[1] >= 0.4:
            dominant_terms.append(
                f"{var.capitalize()} is {best_term[0].capitalize()} ({best_term[1]:.2f})"
            )

    top_traits = ", ".join(dominant_terms[:3]) if dominant_terms else "all inputs are in moderate balance"
    top_rule = fired_rules[0]["label"] if fired_rules else "Baseline fuzzy balance rule"
    top_strength = fired_rules[0]["strength"] if fired_rules else 0.0

    return (
        f"Your Mamdani Fuzzy Inference analysis produced a defuzzified Emotion Score of "
        f"{emotion_score:.1f}/100, classifying your state as {detected_emotion}. "
        f"Key fuzzified inputs showed that {top_traits}. "
        f"The strongest activated fuzzy rule (strength {top_strength:.2f}) was: \"{top_rule}\"."
    )


def analyze_emotion(happiness, sadness, anger, stress, energy, calmness):
    """
    Run full Mamdani Fuzzy Logic emotion analysis on 6 crisp inputs (0-10).

    Returns a dictionary containing crisp inputs, fuzzified membership degrees,
    output membership degrees, fired rules, aggregated curve data for charts,
    defuzzified Emotion Score (0-100), classified emotion, and explanation.
    """
    inputs = {
        "happiness": float(happiness),
        "sadness": float(sadness),
        "anger": float(anger),
        "stress": float(stress),
        "energy": float(energy),
        "calmness": float(calmness),
    }

    for key, val in inputs.items():
        if not (0.0 <= val <= 10.0):
            raise ValueError(f"{key.capitalize()} must be between 0 and 10 (got {val}).")

    # 1. Fuzzification
    memberships = _compute_memberships(inputs)

    # 2. Rule Evaluation + Aggregation + Centroid Defuzzification via scikit-fuzzy
    sim = ctrl.ControlSystemSimulation(_CONTROL_SYSTEM)
    for var_name, val in inputs.items():
        sim.input[var_name] = val

    try:
        sim.compute()
        emotion_score = float(sim.output["emotion_score"])
    except ValueError:
        # Fallback to manual Mamdani aggregation if an unforeseen numerical edge occurs
        _, agg = _evaluate_rules_and_aggregate(memberships)
        emotion_score = (
            float(fuzz.defuzz(OUTPUT_UNIVERSE, agg, "centroid"))
            if np.any(agg > 0)
            else 50.0
        )

    emotion_score = round(max(0.0, min(100.0, emotion_score)), 2)

    # 3. Rule activations and aggregated output curve for visual reporting
    fired_rules, aggregated_curve = _evaluate_rules_and_aggregate(memberships)

    output_memberships = {
        term: round(
            float(fuzz.interp_membership(OUTPUT_UNIVERSE, _OUTPUT_MFS[term], emotion_score)),
            4,
        )
        for term in ("low", "medium", "high")
    }

    # 4. Classify into one of the 7 target emotional categories
    detected_emotion = _classify_emotion(inputs, memberships, emotion_score)
    meta = EMOTION_METADATA[detected_emotion]
    explanation = _build_explanation(
        detected_emotion, emotion_score, inputs, memberships, fired_rules
    )

    # Downsample aggregated output curve every 2 points (0, 2, ..., 100) for compact SVG charts
    sampled_x = OUTPUT_UNIVERSE[::2].tolist()
    sampled_agg = [round(float(v), 4) for v in aggregated_curve[::2]]

    return {
        "inputs": inputs,
        "memberships": memberships,
        "output_memberships": output_memberships,
        "emotion_score": emotion_score,
        "detected_emotion": detected_emotion,
        "emoji": meta["emoji"],
        "color": meta["color"],
        "gradient": meta["gradient"],
        "tagline": meta["tagline"],
        "explanation": explanation,
        "fired_rules": fired_rules[:8],
        "total_fired_rules": len(fired_rules),
        "aggregated_curve": {
            "x": sampled_x,
            "y": sampled_agg,
            "centroid": emotion_score,
        },
        "mf_definitions": {
            "input": {k: {"type": v[0], "params": v[1]} for k, v in INPUT_MF_PARAMS.items()},
            "output": {k: {"type": v[0], "params": v[1]} for k, v in OUTPUT_MF_PARAMS.items()},
        },
    }
