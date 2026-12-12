
from pathlib import Path
import joblib

MODEL_PATH = Path(__file__).resolve().with_name("gridline_classifier.joblib")
model = joblib.load(MODEL_PATH)

def classify_complaint(complaint):
    text = str(complaint).lower().strip()

    if not text:
        return {
            "complaint": text,
            "category": "Needs Review",
            "score": 0.0,
            "review_status": "Needs Review"
        }

    probabilities = model.predict_proba([text])[0]
    best_index = probabilities.argmax()

    category = model.classes_[best_index]
    score = float(probabilities[best_index])

    return {
        "complaint": text,
        "category": category if score >= 0.60 else "Needs Review",
        "predicted_category": category,
        "score": round(score, 4),
        "review_status": "Automatic Prediction" if score >= 0.60 else "Needs Review"
    }

def assess_attention(complaint, category):
    text = str(complaint).lower()

    high_keywords = [
        "flooding", "road submerged", "exposed wire",
        "electrical hazard", "traffic signal not working",
        "traffic lights have stopped working",
        "traffic lights stopped working", "blocked road",
        "large pothole", "fallen tree"
    ]

    medium_keywords = [
        "water accumulating", "water collecting",
        "streetlight out", "streetlight is not working",
        "street light not working", "traffic lights",
        "traffic signal", "broken sidewalk", "overflowing",
        "missed collection", "damaged sign",
        "not been collected", "not working"
    ]

    matched_high = [word for word in high_keywords if word in text]
    matched_medium = [word for word in medium_keywords if word in text]

    if matched_high:
        level, reason = "High", matched_high
    elif matched_medium:
        level, reason = "Medium", matched_medium
    else:
        level, reason = "Routine", []

    return {"attention_level": level, "reason": reason}

def process_complaint(complaint):
    prediction = classify_complaint(complaint)
    attention = assess_attention(
        complaint, prediction["predicted_category"]
    )
    return {**prediction, **attention}
