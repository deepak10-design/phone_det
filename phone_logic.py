import math


class PhoneLogic:

    def __init__(self):
        pass

    def check_usage(self, persons, phones):

        results = []

        used_phones = set()

        for person in persons:

            px1, py1, px2, py2 = person["bbox"]

            person_center_x = (px1 + px2) / 2
            person_center_y = (py1 + py2) / 2

            person_height = py2 - py1

            best_phone = None
            best_distance = float("inf")

            for i, phone in enumerate(phones):

                if i in used_phones:
                    continue

                fx1, fy1, fx2, fy2 = phone["bbox"]

                phone_center_x = (fx1 + fx2) / 2
                phone_center_y = (fy1 + fy2) / 2

                # Phone must lie inside person's box
                if not (px1 <= phone_center_x <= px2):
                    continue

                if not (py1 <= phone_center_y <= py2):
                    continue

                # Ignore phones very close to the feet
                if phone_center_y > py1 + person_height * 0.80:
                    continue

                distance = math.sqrt(
                    (phone_center_x - person_center_x) ** 2 +
                    (phone_center_y - person_center_y) ** 2
                )

                if distance < best_distance:
                    best_distance = distance
                    best_phone = i

            if best_phone is not None:

                used_phones.add(best_phone)

                results.append({
                    "bbox": person["bbox"],
                    "confidence": person["confidence"],
                    "using_phone": True,
                    "phone_bbox": phones[best_phone]["bbox"]
                })

            else:

                results.append({
                    "bbox": person["bbox"],
                    "confidence": person["confidence"],
                    "using_phone": False,
                    "phone_bbox": None
                })

        return results