
import os
os.environ["TF_USE_LEGACY_KERAS"] = "1"

import tensorflow as tf
import tensorflow_hub as hub
import sounddevice as sd
import soundfile as sf
import numpy as np
import csv
import json
import time

SAMPLE_RATE = 16000
DURATION = 5

print("Loading FireWatch Live Audio AI...")

# Load YAMNet
model = hub.load("https://tfhub.dev/google/yamnet/1")

# Load class labels
class_map_path = model.class_map_path().numpy().decode()

with open(class_map_path, newline="", encoding="utf-8") as file:
    class_names = [
        row["display_name"]
        for row in csv.DictReader(file)
    ]

print("Audio AI loaded successfully!")
print("Microphone monitoring started.")
print("Press CTRL + C to stop.")

try:
    while True:

        print("\nListening for 5 seconds...")

        # Record microphone audio
        audio = sd.rec(
            int(DURATION * SAMPLE_RATE),
            samplerate=SAMPLE_RATE,
            channels=1,
            dtype="float32"
        )

        sd.wait()

        audio = audio.flatten()

        # Run YAMNet
        scores, embeddings, spectrogram = model(
            tf.convert_to_tensor(audio, dtype=tf.float32)
        )

        # Average predictions
        mean_scores = tf.reduce_mean(
            scores, axis=0
        ).numpy()

        # Get top 10 predictions
        top_indices = np.argsort(mean_scores)[::-1][:10]

        predictions = []

        print("LIVE AUDIO RESULTS")
        print("------------------")

        for index in top_indices:

            label = class_names[index]
            confidence = float(mean_scores[index])

            print(f"{label}: {confidence * 100:.2f}%")

            predictions.append({
                "sound": label,
                "confidence": round(confidence, 4)
            })

        # Save current audio results
        output = {
            "model": "YAMNet",
            "sample_rate": SAMPLE_RATE,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "top_predictions": predictions
        }

        with open("audio_result.json", "w", encoding="utf-8") as file:
            json.dump(output, file, indent=4)

        print("\nAudio results updated!")

except KeyboardInterrupt:
    print("\nMicrophone monitoring stopped.")

except Exception as error:
    print("Audio monitoring error:", error)
