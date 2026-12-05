
def firewatch_decision(vision_fire, vision_smoke, audio_fire_sound):

    visual_alert = vision_fire or vision_smoke

    if visual_alert and audio_fire_sound:
        return "HIGH PRIORITY: Visual and audio evidence detected. Verify immediately."

    elif visual_alert:
        return "WARNING: Fire or smoke detected visually. Verify the situation."

    elif audio_fire_sound:
        return "AUDIO ALERT: Possible fire-related sound. Check the camera feed."

    else:
        return "NO FIRE EVIDENCE DETECTED: Continue monitoring. This is not an all-clear."


# Test different situations
test_cases = [
    (True, True, True),
    (True, False, False),
    (False, False, True),
    (False, False, False)
]

print("\nFIREWATCH EDGE - DECISION ENGINE")
print("--------------------------------")

for i, (fire, smoke, sound) in enumerate(test_cases, start=1):

    print(f"\nTest {i}")
    print("Fire detected:", fire)
    print("Smoke detected:", smoke)
    print("Fire-related sound:", sound)

    result = firewatch_decision(fire, smoke, sound)

    print("Decision:", result)
