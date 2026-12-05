
from ultralytics import YOLO

model = YOLO("fire_smoke_model.pt")

print("FireWatch model loaded!")

print("Available detection classes:")

for key, value in model.names.items():
    print(key, ":", value)
