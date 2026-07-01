import cv2
import config

from detector import PhoneDetector
from phone_logic import PhoneLogic


# ---------------------------------
# Load Detector
# ---------------------------------

detector = PhoneDetector()
logic = PhoneLogic()

# ---------------------------------
# Open Video
# ---------------------------------

cap = cv2.VideoCapture(config.VIDEO_PATH)

if not cap.isOpened():
    print("Cannot open video.")
    exit()

width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps = cap.get(cv2.CAP_PROP_FPS)

print("Width :", width)
print("Height:", height)
print("FPS   :", fps)

# ---------------------------------
# Save Output
# ---------------------------------

fourcc = cv2.VideoWriter_fourcc(*"mp4v")

writer = cv2.VideoWriter(
    config.OUTPUT_VIDEO,
    fourcc,
    fps,
    (width, height)
)

# ---------------------------------
# Process Video
# ---------------------------------

while True:

    ret, frame = cap.read()

    if not ret:
        break

    # Detect
    persons, phones = detector.detect(frame)

    # Phone Logic
    results = logic.check_usage(persons, phones)

    # ---------------- Phones ----------------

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
            (x1, y1 - 8),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 0, 0),
            2
        )

    # ---------------- Persons ----------------

    for person in results:

        x1, y1, x2, y2 = person["bbox"]

        if person["using_phone"]:

            color = (0, 0, 255)
            label = "USING PHONE"

        else:

            color = (0, 255, 0)
            label = "PERSON"

        cv2.rectangle(
            frame,
            (x1, y1),
            (x2, y2),
            color,
            2
        )

        cv2.putText(
            frame,
            label,
            (x1, y1 - 8),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            color,
            2
        )

    # Show

    cv2.imshow("Phone Detection", frame)

    # Save

    writer.write(frame)

    # Exit

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

# ---------------------------------
# Finish
# ---------------------------------

cap.release()
writer.release()

cv2.destroyAllWindows()

print("Video Saved :", config.OUTPUT_VIDEO)