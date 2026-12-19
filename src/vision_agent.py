
import os
import json
import time
from pathlib import Path

import pandas as pd
from PIL import Image
from google import genai


# ==========================================
# CONFIGURATION
# ==========================================

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY is missing. "
        "Please set it as an environment variable."
    )

client = genai.Client(api_key=API_KEY)

MODEL_NAME = "gemini-3.8-flash"

BASE_DIR = Path(__file__).resolve().parent.parent

FRAME_INDEX_PATH = (
    BASE_DIR / "data" / "frames" / "frame_index.csv"
)


# ==========================================
# GEMINI API RETRY
# ==========================================

def generate_with_retry(image, prompt, max_retries=5):

    for attempt in range(max_retries):

        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=[prompt, image]
            )

            return response

        except Exception as e:

            print(f"\nGemini API Error: {e}")

            if attempt == max_retries - 1:
                raise

            wait_time = 5 * (2 ** attempt)

            print(
                f"Retrying in {wait_time} seconds... "
                f"(Attempt {attempt + 1}/{max_retries})"
            )

            time.sleep(wait_time)


# ==========================================
# ANALYZE SINGLE FRAME
# ==========================================

def describe_frame(image_path):

    try:

        image = Image.open(image_path)

        prompt = """
You are an AI Drone Security Analyst monitoring a property.

Analyze the image and return ONLY a valid JSON object.

Required format:

{
    "description": "Detailed description of the visible scene",
    "objects": ["person", "car", "building"],
    "activities": ["visible activities"],
    "security_concern": "None or describe a visible concern"
}

Rules:
1. Describe only what is visible.
2. Do not invent objects or activities.
3. Do not label people as suspicious without evidence.
4. Do not infer entry or exit from a single image.
5. If no concern is visible, write None.
6. Keep the response concise.
7. Return JSON only, without markdown.
"""

        response = generate_with_retry(image, prompt)

        response_text = response.text.strip()

        # Remove markdown code fences if present
        if response_text.startswith("```"):

            response_text = response_text.replace(
                "```json", ""
            )

            response_text = response_text.replace(
                "```", ""
            )

            response_text = response_text.strip()

        result = json.loads(response_text)

        return {
            "description": str(result.get("description", "")),
            "objects": result.get("objects", []),
            "activities": result.get("activities", []),
            "security_concern": str(
                result.get("security_concern", "None")
            )
        }

    except json.JSONDecodeError:

        print("Gemini returned invalid JSON.")

        return {
            "description": response_text,
            "objects": [],
            "activities": [],
            "security_concern": "Unable to parse response"
        }

    except Exception as e:

        print(f"Frame analysis failed: {e}")

        return {
            "description": "Analysis failed",
            "objects": [],
            "activities": [],
            "security_concern": "Analysis unavailable"
        }


# ==========================================
# ANALYZE ALL FRAMES
# ==========================================

def analyze_all_frames():

    if not FRAME_INDEX_PATH.exists():

        print("Frame index CSV not found!")
        print(f"Expected location: {FRAME_INDEX_PATH}")

        return

    df = pd.read_csv(FRAME_INDEX_PATH)

    # Fix Pandas column data types
    # Gemini responses are text, not numbers

    text_columns = [
        "description",
        "objects",
        "event",
        "security_concern"
    ]

    for col in text_columns:

        if col not in df.columns:
            df[col] = ""

        df[col] = df[col].fillna("").astype("object")

    total_frames = len(df)

    print("\n======================================")
    print("   DRONE SECURITY AI FRAME ANALYSIS")
    print("======================================")

    for index, row in df.iterrows():

        frame_id = row["frame_id"]
        image_path = row["image_path"]

        print(f"\nAnalyzing frame {index + 1}/{total_frames}")
        print(f"Frame ID: {frame_id}")

        # Skip frames that were already analyzed successfully

        if str(df.at[index, "description"]).strip():

            print("Frame already analyzed. Skipping...")
            continue

        # Check image availability

        if not os.path.exists(image_path):

            print(f"Image not found: {image_path}")

            df.at[index, "description"] = "Image not found"
            df.at[index, "objects"] = "[]"
            df.at[index, "event"] = "[]"
            df.at[index, "security_concern"] = "Image missing"

            df.to_csv(FRAME_INDEX_PATH, index=False)

            continue

        # Analyze frame using Gemini

        result = describe_frame(image_path)

        description = result["description"]
        objects = result["objects"]
        activities = result["activities"]
        security_concern = result["security_concern"]

        # Store results

        df.at[index, "description"] = description

        df.at[index, "objects"] = json.dumps(objects)

        df.at[index, "event"] = json.dumps(activities)

        df.at[index, "security_concern"] = security_concern

        # Display results

        print("\nDescription:")
        print(description)

        print("\nObjects:")
        print(objects)

        print("\nActivities:")
        print(activities)

        print("\nSecurity Concern:")
        print(security_concern)

        # Save progress immediately

        df.to_csv(FRAME_INDEX_PATH, index=False)

        print("\nFrame saved successfully!")

    print("\n======================================")
    print("       FRAME ANALYSIS COMPLETED")
    print("======================================")

    print(f"\nCSV results saved at:\n{FRAME_INDEX_PATH}")


# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":

    analyze_all_frames()
