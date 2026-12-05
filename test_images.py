
from ultralytics import YOLO
import cv2
import os

model = YOLO("fire_smoke_model.pt")

folder = "test_images"

for filename in os.listdir(folder):

    path = os.path.join(folder, filename)

    if not filename.lower().endswith(
        (".jpg", ".jpeg", ".png")
    ):
        continue

    print("\nTesting:", filename)

    results = model.predict(
        source=path,
        imgsz=416,
        conf=0.35,
        device="cpu",
        verbose=False
    )

    result = results[0]

    if len(result.boxes) > 0:

        for box in result.boxes:

            class_id = int(box.cls.item())
            confidence = float(box.conf.item())

            name = model.names[class_id]

            print(
                f"Detected: {name} "
                f"| Confidence: {confidence:.2f}"
            )

    else:
        print("No fire or smoke detected.")

    output = result.plot()

    cv2.imshow("FireWatch Detection", output)

    cv2.waitKey(0)

cv2.destroyAllWindows()
