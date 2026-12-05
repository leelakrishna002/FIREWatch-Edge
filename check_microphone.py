
import sounddevice as sd

print("Available audio devices:\n")

devices = sd.query_devices()

for index, device in enumerate(devices):

    print(
        f"Device {index}: {device['name']}"
    )

    print(
        "Input channels:",
        device['max_input_channels']
    )

    print("-------------------------")
