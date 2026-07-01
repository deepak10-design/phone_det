import cv2
import time
import config

from detector import PhoneDetector
from phone_logic import PhoneLogic

# ===================================================
# CHANGE THIS TO YOUR RTSP URL
# ===================================================

RTSP_URL = "rtsp://admin:123456@192.168.1.210/live/0/main"

# ===================================================
# Initialize
# ===================================================

detector = PhoneDetector()
logic = PhoneLogic()

# ===================================================
# Open CCTV
# ===================================================

cap = cv2.VideoCapture(RTSP_URL, cv2.CAP_FFMPEG)

if not cap.isOpened():
    print("Cannot connect to CCTV.")
    exit()

width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps = cap.get(cv2.CAP_PROP_FPS)

if fps == 0:
    fps = 25

print("Connected Successfully")
print("Width :", width)
print("Height:", height)
print("FPS   :", fps)

# ===================================================
# Output Video
# ===================================================

fourcc = cv2.VideoWriter_fourcc(*"mp4v")

writer = cv2.VideoWriter(
    config.OUTPUT_VIDEO,
    fourcc,
    fps,
    (1280, 720)
)

frame_count = 0

prev_time = time.time()

# ===================================================
# Main Loop
# ===================================================

while True:

    ret, frame = cap.read()

    if not ret:
        print("Frame Lost... Reconnecting")

        cap.release()
        time.sleep(2)

        cap = cv2.VideoCapture(RTSP_URL, cv2.CAP_FFMPEG)

        continue

    # -----------------------------------------
    # Skip Frames
    # -----------------------------------------

    frame_count += 1

    if frame_count % 2 != 0:
        continue

    # -----------------------------------------
    # Resize
    # -----------------------------------------

    frame = cv2.resize(frame, (1280, 720))

    # -----------------------------------------
    # Detection
    # -----------------------------------------

    persons, phones = detector.detect(frame)

    # -----------------------------------------
    # Phone Logic
    # -----------------------------------------

    results = logic.check_usage(persons, phones)

    # -----------------------------------------
    # Draw Phones
    # -----------------------------------------

    for phone in phones:

        x1, y1, x2, y2 = phone["bbox"]

        cv2.rectangle(
            frame,
            (x1, y1),
            (x2, y2),
            (255, 0, 0),
            2
        )

        cv2.putText(
            frame,
            "PHONE",
            (x1, y1 - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255,0,0),
            2
        )

    # -----------------------------------------
    # Draw Persons
    # -----------------------------------------

    for person in results:

        x1, y1, x2, y2 = person["bbox"]

        if person["using_phone"]:

            color = (0,0,255)
            text = "USING PHONE"

        else:

            color = (0,255,0)
            text = "PERSON"

        cv2.rectangle(
            frame,
            (x1,y1),
            (x2,y2),
            color,
            2
        )

        cv2.putText(
            frame,
            text,
            (x1,y1-10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            color,
            2
        )

    # -----------------------------------------
    # FPS
    # -----------------------------------------

    current_time = time.time()

    fps_value = 1 / (current_time - prev_time)

    prev_time = current_time

    cv2.putText(
        frame,
        f"FPS : {fps_value:.2f}",
        (20,40),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0,255,255),
        2
    )

    # -----------------------------------------
    # Display
    # -----------------------------------------

    cv2.imshow("CCTV Phone Detection", frame)

    writer.write(frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# ===================================================
# Release
# ===================================================

cap.release()

writer.release()

cv2.destroyAllWindows()

print("\nFinished")
print("Video Saved :", config.OUTPUT_VIDEO)