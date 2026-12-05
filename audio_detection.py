
import os
os.environ["TF_USE_LEGACY_KERAS"] = "1"

import tensorflow as tf
import tensorflow_hub as hub
import soundfile as sf
import numpy as np
import csv
import json

print("Loading FireWatch Audio AI...")

# Load pretrained YAMNet
model = hub.load("https://tfhub.dev/google/yamnet/1")

# Load recorded audio
audio, sample_rate = sf.read(
    "test_audio.wav",
    dtype="float32"
)

# Convert stereo to mono
if audio.ndim > 1:
    audio = np.mean(audio, axis=1)

# Check sample rate
if sample_rate != 16000:
    raise ValueError("Audio must be recorded at 16000 Hz.")

print("Audio loaded successfully!")

# Run audio prediction
scores, embeddings, spectrogram = model(
    tf.convert_to_tensor(audio, dtype=tf.float32)
)

# Load sound category names
class_map_path = model.class_map_path().numpy().decode()

with open(class_map_path, newline="", encoding="utf-8") as file:
    class_names = [
        row["display_name"]
        for row in csv.DictReader(file)
    ]

# Average predictions
mean_scores = tf.reduce_mean(scores, axis=0).numpy()

# Get top 10 sound categories
top_indices = np.argsort(mean_scores)[::-1][:10]

audio_results = []

print("\nFIREWATCH AUDIO ANALYSIS")
print("------------------------")

for index in top_indices:

    label = class_names[index]
    confidence = float(mean_scores[index])

    print(f"{label}: {confidence * 100:.2f}%")

    audio_results.append({
        "sound": label,
        "confidence": round(confidence, 4)
    })

# Save results to JSON
output = {
    "model": "YAMNet",
    "sample_rate": sample_rate,
    "audio_file": "test_audio.wav",
    "top_predictions": audio_results
}

with open("audio_result.json", "w", encoding="utf-8") as file:
    json.dump(output, file, indent=4)

print("\nAudio analysis completed!")
print("Results saved to audio_result.json")
