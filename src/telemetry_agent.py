
import pandas as pd
from pathlib import Path
import random

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
TELEMETRY_DIR = DATA_DIR / "telemetry"

TELEMETRY_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = TELEMETRY_DIR / "drone_telemetry.csv"
ALERT_FILE = TELEMETRY_DIR / "telemetry_alerts.csv"


def generate_telemetry():
    """Generate simulated drone telemetry for 8 video frames."""

    telemetry_data = []

    for frame_id in range(8):

        timestamp = round(frame_id * 1.97, 2)

        latitude = 18.5204 + random.uniform(-0.0001, 0.0001)
        longitude = 73.8567 + random.uniform(-0.0001, 0.0001)

        altitude = random.uniform(20, 45)
        speed = random.uniform(2, 8)
        battery = 100 - (frame_id * 5)

        # Simulate a low battery condition for testing
        if frame_id == 6:
            battery = 15

        telemetry_data.append({
            "frame_id": frame_id,
            "timestamp_seconds": timestamp,
            "latitude": round(latitude, 6),
            "longitude": round(longitude, 6),
            "altitude_m": round(altitude, 2),
            "speed_mps": round(speed, 2),
            "battery_percent": battery,
            "flight_status": "ACTIVE"
        })

    df = pd.DataFrame(telemetry_data)

    df.to_csv(OUTPUT_FILE, index=False)

    print("Drone telemetry generated successfully!")
    print(df)

    return df


def detect_telemetry_events(df):
    """Detect possible drone safety issues."""

    alerts = []

    print("\nStarting Drone Telemetry Analysis...\n")

    for _, row in df.iterrows():

        alert_type = "NORMAL_FLIGHT"
        severity = "LOW"
        message = "Drone telemetry is within normal limits."

        if row["battery_percent"] <= 20:
            alert_type = "LOW_BATTERY"
            severity = "HIGH"
            message = "Drone battery is critically low."

        elif row["altitude_m"] > 60:
            alert_type = "ABNORMAL_ALTITUDE"
            severity = "MEDIUM"
            message = "Drone altitude is above the expected limit."

        elif row["speed_mps"] > 12:
            alert_type = "EXCESSIVE_SPEED"
            severity = "MEDIUM"
            message = "Drone speed is above the expected limit."

        alerts.append({
            "frame_id": int(row["frame_id"]),
            "timestamp_seconds": row["timestamp_seconds"],
            "alert_type": alert_type,
            "severity": severity,
            "battery_percent": row["battery_percent"],
            "altitude_m": row["altitude_m"],
            "speed_mps": row["speed_mps"],
            "message": message
        })

        print(
            f"Frame {int(row['frame_id'])} | "
            f"{alert_type} | {severity}"
        )

    alerts_df = pd.DataFrame(alerts)

    alerts_df.to_csv(ALERT_FILE, index=False)

    print("\nTelemetry Analysis Completed!")
    print("Total frames:", len(df))

    print("\nAlert Summary:")
    print(alerts_df["alert_type"].value_counts())

    print("\nSeverity Summary:")
    print(alerts_df["severity"].value_counts())

    print("\nOutput saved at:", ALERT_FILE)

    return alerts_df


if __name__ == "__main__":

    telemetry_df = generate_telemetry()

    detect_telemetry_events(telemetry_df)
