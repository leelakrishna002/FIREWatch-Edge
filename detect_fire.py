
from ultralytics import YOLO
import cv2
import json
import time

print("Starting FireWatch Edge Vision AI...")

model = YOLO("fire_smoke_model.pt")

print("AI model loaded successfully!")
print("Opening laptop camera...")

try:
    results = model.predict(
        source=0,
        show=False,
        conf=0.35,
        imgsz=416,
        device="cpu",
        stream=True
    )

    for result in results:

        fire_detected = False
        smoke_detected = False

        # Read AI detections
        for box in result.boxes:
            class_id = int(box.cls[0])
            label = model.names[class_id].lower()

            if "fire" in label:
                fire_detected = True

            elif "smoke" in label:
                smoke_detected = True

        # Save detection results
        vision_data = {
            "fire_detected": fire_detected,
            "smoke_detected": smoke_detected,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }

        with open("vision_result.json", "w") as file:
            json.dump(vision_data, file, indent=4)

        # Generate annotated camera frame
        annotated_frame = result.plot()

        # Save frame for dashboard
        cv2.imwrite("camera_frame.png", annotated_frame)

except KeyboardInterrupt:
    print("\nCamera stopped by user.")

finally:
    print("FireWatch Vision AI stopped.")
