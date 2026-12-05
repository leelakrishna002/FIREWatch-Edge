
import sounddevice as sd
import numpy as np
import wave

# Recording settings
duration = 8
sample_rate = 16000
channels = 1

print("FireWatch Audio Intelligence")
print("----------------------------")

print("Recording will start in 2 seconds...")
sd.sleep(2000)

print("Recording started! Speak or make normal environmental sounds.")

# Record audio
audio = sd.rec(
    int(duration * sample_rate),
    samplerate=sample_rate,
    channels=channels,
    dtype="int16"
)

sd.wait()

print("Recording completed!")

# Save audio as WAV
with wave.open("test_audio.wav", "wb") as file:

    file.setnchannels(channels)
    file.setsampwidth(2)
    file.setframerate(sample_rate)

    file.writeframes(audio.tobytes())

print("Audio saved as test_audio.wav")
