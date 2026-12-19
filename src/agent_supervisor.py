
import pandas as pd
import json
from pathlib import Path

# ==========================================
# AGENT SUPERVISOR
# Coordinates all drone security agents
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

VISION_FILE = DATA_DIR / "frames" / "frame_index.csv"
SECURITY_FILE = DATA_DIR / "events" / "security_alerts.csv"
TELEMETRY_FILE = DATA_DIR / "telemetry" / "drone_telemetry.csv"
TELEMETRY_ALERT_FILE = DATA_DIR / "telemetry" / "telemetry_alerts.csv"

OUTPUT_DIR = DATA_DIR / "reports"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

CSV_OUTPUT = OUTPUT_DIR / "combined_security_report.csv"
JSON_OUTPUT = OUTPUT_DIR / "combined_security_report.json"


def load_csv(file_path):
    """Load a CSV file safely."""

    if not file_path.exists():
        raise FileNotFoundError(
            f"Required file not found: {file_path}"
        )

    return pd.read_csv(file_path)


def normalize_values(df):
    """Clean empty and missing values."""

    df = df.copy()

    for col in df.columns:
        df[col] = df[col].astype("object")
        df[col] = df[col].where(df[col].notna(), "")

    return df


def run_supervisor():

    print("\n======================================")
    print("   DRONE SECURITY AGENT SUPERVISOR")
    print("======================================\n")

    # --------------------------------------
    # 1. Load outputs from all agents
    # --------------------------------------

    print("Loading Vision Agent output...")
    vision_df = normalize_values(load_csv(VISION_FILE))

    print("Loading Security Event Agent output...")
    security_df = normalize_values(load_csv(SECURITY_FILE))

    print("Loading Drone Telemetry...")
    telemetry_df = normalize_values(load_csv(TELEMETRY_FILE))

    print("Loading Telemetry Alert Agent output...")
    telemetry_alert_df = normalize_values(
        load_csv(TELEMETRY_ALERT_FILE)
    )

    # --------------------------------------
    # 2. Rename columns to avoid conflicts
    # --------------------------------------

    vision_df = vision_df.rename(columns={
        "description": "vision_description",
        "objects": "detected_objects",
        "event": "detected_activities",
        "security_concern": "vision_security_concern"
    })

    security_df = security_df.rename(columns={
        "event_type": "security_event_type",
        "description": "security_description",
        "severity": "security_severity"
    })

    telemetry_alert_df = telemetry_alert_df.rename(columns={
        "alert_type": "telemetry_alert_type",
        "severity": "telemetry_severity",
        "message": "telemetry_message"
    })

    # --------------------------------------
    # 3. Merge vision and security results
    # --------------------------------------

    print("\nCombining Vision and Security results...")

    combined_df = pd.merge(
        vision_df,
        security_df,
        on="frame_id",
        how="left",
        suffixes=("", "_security")
    )

    # --------------------------------------
    # 4. Merge drone telemetry
    # --------------------------------------

    print("Combining Drone Telemetry...")

    combined_df = pd.merge(
        combined_df,
        telemetry_df,
        on="frame_id",
        how="left",
        suffixes=("", "_telemetry")
    )

    # --------------------------------------
    # 5. Merge telemetry alerts
    # --------------------------------------

    combined_df = pd.merge(
        combined_df,
        telemetry_alert_df,
        on="frame_id",
        how="left",
        suffixes=("", "_alert")
    )

    # --------------------------------------
    # 6. Determine final security status
    # --------------------------------------

    final_status = []
    final_severity = []

    for _, row in combined_df.iterrows():

        security_type = str(
            row.get("security_event_type", "")
        ).upper()

        telemetry_type = str(
            row.get("telemetry_alert_type", "")
        ).upper()

        vision_concern = str(
            row.get("vision_security_concern", "")
        ).strip().lower()

        security_severity = str(
            row.get("security_severity", "")
        ).upper()

        telemetry_severity = str(
            row.get("telemetry_severity", "")
        ).upper()

        status = "NORMAL"
        severity = "LOW"

        # Vision analysis unavailable
        if (
            "ANALYSIS_UNAVAILABLE" in security_type
            or "analysis failed" in vision_concern
        ):
            status = "ANALYSIS_UNAVAILABLE"
            severity = "UNKNOWN"

        # Security event detected
        elif security_type not in (
            "", "ROUTINE_ACTIVITY", "NONE", "NAN"
        ):
            status = "SECURITY_ALERT"
            severity = security_severity or "MEDIUM"

        # Telemetry warning
        if telemetry_type not in (
            "", "NORMAL_FLIGHT", "NONE", "NAN"
        ):
            if status == "NORMAL":
                status = "DRONE_SAFETY_ALERT"

            if telemetry_severity == "HIGH":
                severity = "HIGH"

            elif (
                telemetry_severity == "MEDIUM"
                and severity != "HIGH"
            ):
                severity = "MEDIUM"

        final_status.append(status)
        final_severity.append(severity)

    combined_df["final_status"] = final_status
    combined_df["final_severity"] = final_severity

    # --------------------------------------
    # 7. Save combined report
    # --------------------------------------

    combined_df.to_csv(CSV_OUTPUT, index=False)

    combined_df.to_json(
        JSON_OUTPUT,
        orient="records",
        indent=4
    )

    # --------------------------------------
    # 8. Print summary
    # --------------------------------------

    print("\n======================================")
    print("      SUPERVISOR ANALYSIS DONE")
    print("======================================")

    print("\nTotal Frames:", len(combined_df))

    print("\nFinal Status Summary:")
    print(combined_df["final_status"].value_counts())

    print("\nFinal Severity Summary:")
    print(combined_df["final_severity"].value_counts())

    print("\nFrame-wise Results:\n")

    for _, row in combined_df.iterrows():

        print(
            f"Frame {row['frame_id']} | "
            f"{row['final_status']} | "
            f"{row['final_severity']}"
        )

    print("\nCombined report saved:")
    print(CSV_OUTPUT)

    print("\nJSON report saved:")
    print(JSON_OUTPUT)

    return combined_df


if __name__ == "__main__":
    run_supervisor()
