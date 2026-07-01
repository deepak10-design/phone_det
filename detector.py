'''from ultralytics import YOLO
import config


class PhoneDetector:

    def __init__(self):

        # Load trained model
        self.model = YOLO(config.MODEL_PATH)

    def detect(self, image):

        results = self.model(
            image,
            conf=config.CONFIDENCE,
             imgsz=1280,
            verbose=False
        )[0]

        persons = []
        phones = []

        for box in results.boxes:

            cls = int(box.cls[0])
            label = self.model.names[cls]
            conf = float(box.conf[0])

            x1, y1, x2, y2 = map(int, box.xyxy[0])

            detection = {
                "bbox": (x1, y1, x2, y2),
                "confidence": conf
            }

            if label == config.PERSON_CLASS:
                persons.append(detection)

            elif label == config.PHONE_CLASS:
                phones.append(detection)

        return persons, phones'''
from ultralytics import YOLO
import config


class PhoneDetector:

    def __init__(self):

        # Load trained model
        self.model = YOLO(config.MODEL_PATH)

    def detect(self, image):

        results = self.model(
            image,
            imgsz=1280,          # Better for small phones
            conf=0.25,           # Lower confidence
            iou=0.45,
            verbose=False
        )[0]

        persons = []
        phones = []

        for box in results.boxes:

            cls = int(box.cls[0])
            label = self.model.names[cls]
            confidence = float(box.conf[0])

            x1, y1, x2, y2 = map(int, box.xyxy[0])

            # Ignore tiny detections
            width = x2 - x1
            height = y2 - y1

            if width < 12 or height < 12:
                continue

            detection = {
                "bbox": (x1, y1, x2, y2),
                "confidence": confidence
            }

            if label == config.PERSON_CLASS:
                persons.append(detection)

            elif label == config.PHONE_CLASS:
                phones.append(detection)

        return persons, phones