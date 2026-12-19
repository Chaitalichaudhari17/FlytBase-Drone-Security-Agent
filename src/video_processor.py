
import cv2
import os
import pandas as pd


def extract_frames(video_path, output_folder, interval_seconds=2):

    if not os.path.exists(video_path):
        print("Video file not found!")
        return

    os.makedirs(output_folder, exist_ok=True)

    video = cv2.VideoCapture(video_path)

    if not video.isOpened():
        print("Unable to open video!")
        return

    fps = video.get(cv2.CAP_PROP_FPS)
    total_frames = int(video.get(cv2.CAP_PROP_FRAME_COUNT))

    if fps <= 0:
        print("Invalid video frame rate!")
        video.release()
        return

    duration = total_frames / fps
    frame_interval = max(1, int(fps * interval_seconds))

    frame_index = 0
    saved_frames = 0
    frame_records = []

    print(f"Video FPS: {fps}")
    print(f"Video Duration: {duration:.2f} seconds")

    while True:

        success, frame = video.read()

        if not success:
            break

        if frame_index % frame_interval == 0:

            timestamp = frame_index / fps

            image_name = f"frame_{saved_frames:04d}.jpg"

            image_path = os.path.join(
                output_folder,
                image_name
            )

            cv2.imwrite(image_path, frame)

            frame_records.append({
                "frame_id": saved_frames,
                "video_frame_number": frame_index,
                "timestamp_seconds": round(timestamp, 2),
                "image_path": image_path,
                "description": "",
                "objects": "",
                "event": ""
            })

            saved_frames += 1

        frame_index += 1

    video.release()

    index_df = pd.DataFrame(frame_records)

    index_path = os.path.join(
        output_folder,
        "frame_index.csv"
    )

    index_df.to_csv(index_path, index=False)

    print(f"Total frames extracted: {saved_frames}")
    print(f"Frame index saved at: {index_path}")


if __name__ == "__main__":

    video_path = "data/videos/security_video.mp4"
    output_folder = "data/frames"

    extract_frames(
        video_path,
        output_folder,
        interval_seconds=2
    )
