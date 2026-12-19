
import pandas as pd
import json
import re
from pathlib import Path

# ==========================================
# IMPROVED SECURITY EVENT DETECTION AGENT
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "frames" / "frame_index.csv"

OUTPUT_DIR = BASE_DIR / "data" / "events"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "security_alerts.csv"


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def clean_text(value):
    """Convert missing values to safe text."""

    if value is None:
        return ""

    text = str(value).strip()

    if text.lower() in ["none", "nan", "null", ""]:
        return ""

    return text


def parse_list(value):
    """Parse JSON list or ordinary text."""

    value = clean_text(value)

    if not value:
        return []

    try:
        result = json.loads(value)

        if isinstance(result, list):
            return [str(item).lower() for item in result]

    except Exception:
        pass

    return [value.lower()]


def contains_keyword(text, keywords):
    """Check whether text contains a security-related keyword."""

    text = text.lower()

    return any(
        re.search(r"\b" + re.escape(word) + r"\b", text)
        for word in keywords
    )


# ==========================================
# SECURITY CLASSIFICATION
# ==========================================

def classify_frame(row):

    description = clean_text(row.get("description", ""))
    security_concern = clean_text(
        row.get("security_concern", "")
    )

    objects = parse_list(row.get("objects", ""))
    activities = parse_list(row.get("event", ""))

    combined_text = (
        description + " "
        + security_concern + " "
        + " ".join(objects) + " "
        + " ".join(activities)
    ).lower()

    # --------------------------------------
    # 1. Missing or failed AI analysis
    # --------------------------------------

    if (
        not description
        or "analysis failed" in description.lower()
        or "analysis unavailable" in description.lower()
    ):

        return {
            "event_type": "ANALYSIS_UNAVAILABLE",
            "severity": "UNKNOWN",
            "confidence": 0.0,
            "status": "REVIEW_REQUIRED",
            "explanation": (
                "Frame analysis is unavailable. "
                "Security status cannot be confirmed."
            ),
            "security_concern": "Analysis unavailable"
        }

    # --------------------------------------
    # 2. High priority safety hazards
    # --------------------------------------

    high_keywords = [
        "fire",
        "smoke",
        "explosion",
        "weapon",
        "armed",
        "break-in",
        "break in",
        "forced entry",
        "violent"
    ]

    if contains_keyword(combined_text, high_keywords):

        return {
            "event_type": "SAFETY_OR_SECURITY_ALERT",
            "severity": "HIGH",
            "confidence": 0.85,
            "status": "REVIEW_REQUIRED",
            "explanation": (
                "Potential serious safety or security hazard "
                "mentioned in the frame analysis."
            ),
            "security_concern": combined_text
        }

    # --------------------------------------
    # 3. Potential unauthorized access
    # --------------------------------------

    access_keywords = [
        "unauthorized access",
        "restricted area",
        "intruder",
        "intrusion",
        "entered restricted",
        "trespassing"
    ]

    if contains_keyword(combined_text, access_keywords):

        return {
            "event_type": "POTENTIAL_UNAUTHORIZED_ACCESS",
            "severity": "HIGH",
            "confidence": 0.80,
            "status": "REVIEW_REQUIRED",
            "explanation": (
                "Possible unauthorized access detected "
                "in the frame description."
            ),
            "security_concern": combined_text
        }

    # --------------------------------------
    # 4. Suspicious activity
    # --------------------------------------

    suspicious_keywords = [
        "loitering",
        "suspicious activity",
        "unusual movement",
        "unattended object",
        "repeated entry",
        "repeated visits",
        "unusual behavior",
        "unusual behaviour"
    ]

    if contains_keyword(combined_text, suspicious_keywords):

        return {
            "event_type": "SUSPICIOUS_ACTIVITY",
            "severity": "MEDIUM",
            "confidence": 0.70,
            "status": "REVIEW_REQUIRED",
            "explanation": (
                "Potential suspicious activity mentioned "
                "in the frame analysis."
            ),
            "security_concern": combined_text
        }

    # --------------------------------------
    # 5. Explicit safety concern from vision
    # --------------------------------------

    if security_concern:

        return {
            "event_type": "POTENTIAL_SECURITY_CONCERN",
            "severity": "MEDIUM",
            "confidence": 0.65,
            "status": "REVIEW_REQUIRED",
            "explanation": (
                "The Vision Agent reported a security concern. "
                "Human verification is recommended."
            ),
            "security_concern": security_concern
        }

    # --------------------------------------
    # 6. Routine activity
    # --------------------------------------

    return {
        "event_type": "ROUTINE_ACTIVITY",
        "severity": "LOW",
        "confidence": 0.90,
        "status": "NORMAL",
        "explanation": (
            "No explicit security threat was identified "
            "in the available frame description."
        ),
        "security_concern": ""
    }


# ==========================================
# RUN SECURITY AGENT
# ==========================================

def run_security_agent():

    print("\n======================================")
    print("  IMPROVED SECURITY EVENT DETECTION")
    print("======================================\n")

    if not INPUT_FILE.exists():

        raise FileNotFoundError(
            f"Frame index not found: {INPUT_FILE}"
        )

    df = pd.read_csv(INPUT_FILE)

    results = []

    for _, row in df.iterrows():

        frame_id = row.get("frame_id", -1)
        timestamp = row.get("timestamp_seconds", -1)

        result = classify_frame(row)

        results.append({
            "frame_id": frame_id,
            "timestamp_seconds": timestamp,
            "event_type": result["event_type"],
            "severity": result["severity"],
            "confidence": result["confidence"],
            "status": result["status"],
            "description": clean_text(
                row.get("description", "")
            ),
            "objects": clean_text(
                row.get("objects", "")
            ),
            "activities": clean_text(
                row.get("event", "")
            ),
            "security_concern": result["security_concern"],
            "explanation": result["explanation"]
        })

        print(
            f"Frame {frame_id} | "
            f"{result['event_type']} | "
            f"{result['severity']} | "
            f"{result['status']}"
        )

    results_df = pd.DataFrame(results)

    results_df.to_csv(
        OUTPUT_FILE,
        index=False
    )

    print("\nSecurity Analysis Completed!")

    print("\nTotal Frames:", len(results_df))

    print("\nEvent Summary:")
    print(results_df["event_type"].value_counts())

    print("\nSeverity Summary:")
    print(results_df["severity"].value_counts())

    print("\nReview Required:")
    print(
        (results_df["status"] == "REVIEW_REQUIRED").sum()
    )

    print("\nSaved output:")
    print(OUTPUT_FILE)

    return results_df


# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":

    run_security_agent()
