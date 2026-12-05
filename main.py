
import cv2
from datetime import datetime

# Open the laptop's default camera
camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Error: Unable to access the webcam.")
    raise SystemExit(1)

print("FireWatch Edge started.")
print("Press Q to exit.")

while True:
    success, frame = camera.read()

    if not success:
        print("Unable to read camera frame.")
        break

    # Resize the frame to reduce processing load
    frame = cv2.resize(frame, (640, 480))

    # Add project name
    cv2.putText(
        frame,
        "FIREWATCH EDGE - CAMERA MONITORING",
        (15, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (0, 255, 0),
        2
    )

    # Display current timestamp
    timestamp = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    cv2.putText(
        frame,
        timestamp,
        (15, 460),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        (255, 255, 255),
        1
    )

    # Display camera window
    cv2.imshow("FireWatch Edge", frame)

    # Exit when Q is pressed
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()
