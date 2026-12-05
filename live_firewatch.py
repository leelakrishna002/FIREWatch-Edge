
import json
import os
import time

print("FIREWATCH EDGE - MULTIMODAL MONITORING")
print("---------------------------------------")

def read_json(filename):

    if not os.path.exists(filename):
        return None

    try:
        with open(filename, "r", encoding="utf-8") as file:
            return json.load(file)

    except (json.JSONDecodeError, OSError):
        return None


def firewatch_decision(vision, audio):

    fire = vision.get("fire_detected", False)
    smoke = vision.get("smoke_detected", False)

    # YAMNet is a general sound classifier.
    # These labels are supporting evidence, not proof of fire.
    predictions = audio.get("top_predictions", [])

    sound_labels = [
        item["sound"].lower()
        for item in predictions
    ]

    audio_evidence = any(
        any(word in label for word in ["fire", "crackle", "wood crack"])
        for label in sound_labels
    )

    if fire and audio_evidence:
        return "HIGH PRIORITY - Visual and audio evidence. Verify immediately."

    elif fire or smoke:
        return "WARNING - Visual fire/smoke evidence. Verify immediately."

    elif audio_evidence:
        return "AUDIO ALERT - Possible fire-related sound. Check the camera."

    else:
        return "NO FIRE EVIDENCE DETECTED - Continue monitoring. Not an all-clear."


while True:

    vision = read_json("vision_result.json")
    audio = read_json("audio_result.json")

    if vision is None or audio is None:
        print("\nWaiting for valid vision and audio results...")
    else:
        decision = firewatch_decision(vision, audio)

        print("\nTime:", time.strftime("%H:%M:%S"))
        print("Fire:", vision.get("fire_detected"))
        print("Smoke:", vision.get("smoke_detected"))
        print("Decision:", decision)

    time.sleep(3)
