import winsound
import csv
from PIL import Image, ImageTk, ImageOps
import tkinter as tk
import json
import os
import time

# ==========================================
# FIREWATCH EDGE - MONITORING DASHBOARD
# ==========================================

root = tk.Tk()
root.title("FireWatch Edge - Monitoring Dashboard")
root.geometry("1250x850")
root.minsize(1000, 700)
root.configure(bg="#101827")

# Colors
BG = "#101827"
PANEL = "#1e293b"
CARD = "#263449"
WHITE = "#ffffff"
GREEN = "#22c55e"
RED = "#ef4444"
YELLOW = "#facc15"
BLUE = "#38bdf8"
GREY = "#94a3b8"

# Keep image reference alive and track the last logged state.
camera_image_ref = None
last_event_state = None
last_alarm_state = False
HISTORY_FILE = "alert_history.csv"

# Emergency escalation tracking
fire_start_time = None
emergency_triggered = False
EMERGENCY_THRESHOLD = 10  # seconds

# ==========================================
# HELPER FUNCTIONS
# ==========================================

def create_label(parent, text, size=13, color=WHITE, bold=False):
    return tk.Label(
        parent,
        text=text,
        bg=parent.cget("bg"),
        fg=color,
        font=("Arial", size, "bold" if bold else "normal"),
        anchor="w",
        justify="left"
    )


def read_json(filename):
    try:
        with open(filename, "r", encoding="utf-8") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return None


def is_fresh(filename, seconds=15):
    try:
        age = time.time() - os.path.getmtime(filename)
        return age <= seconds
    except OSError:
        return False


# ==========================================
# HEADER
# ==========================================

header = tk.Label(
    root,
    text="FIREWATCH EDGE",
    font=("Arial", 28, "bold"),
    bg=BG,
    fg=BLUE
)
header.pack(pady=(20, 5))

subtitle = tk.Label(
    root,
    text="Offline-First Multimodal Fire Monitoring System",
    font=("Arial", 12),
    bg=BG,
    fg=GREY
)
subtitle.pack(pady=(0, 20))


# ==========================================
# SCROLLABLE DASHBOARD CONTAINER
# ==========================================

content_area = tk.Frame(root, bg=BG)
content_area.pack(fill="both", expand=True, padx=10)

dashboard_canvas = tk.Canvas(
    content_area,
    bg=BG,
    highlightthickness=0
)

scrollbar = tk.Scrollbar(
    content_area,
    orient="vertical",
    command=dashboard_canvas.yview
)

scrollable_frame = tk.Frame(
    dashboard_canvas,
    bg=BG
)

scrollable_frame.bind(
    "<Configure>",
    lambda event: dashboard_canvas.configure(
        scrollregion=dashboard_canvas.bbox("all")
    )
)

canvas_window = dashboard_canvas.create_window(
    (0, 0),
    window=scrollable_frame,
    anchor="nw"
)

dashboard_canvas.configure(
    yscrollcommand=scrollbar.set
)

dashboard_canvas.pack(
    side="left",
    fill="both",
    expand=True
)

scrollbar.pack(
    side="right",
    fill="y"
)

dashboard_canvas.bind(
    "<Configure>",
    lambda event: dashboard_canvas.itemconfigure(
        canvas_window,
        width=event.width
    )
)

# Mouse wheel scrolling on Windows
def scroll_dashboard(event):
    dashboard_canvas.yview_scroll(
        int(-1 * (event.delta / 120)),
        "units"
    )

dashboard_canvas.bind_all(
    "<MouseWheel>",
    scroll_dashboard
)

# ==========================================
# MAIN DASHBOARD
# ==========================================

main_panel = tk.Frame(
    scrollable_frame,
    bg=PANEL,
    padx=20,
    pady=20
)
main_panel.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=10
)

# Two-column layout
main_panel.grid_columnconfigure(0, weight=3)
main_panel.grid_columnconfigure(1, weight=2)
main_panel.grid_rowconfigure(0, weight=1)


# ==========================================
# LEFT SIDE - CAMERA MONITORING
# ==========================================

left_panel = tk.Frame(
    main_panel,
    bg=PANEL,
    padx=10,
    pady=10
)
left_panel.grid(
    row=0,
    column=0,
    sticky="nsew"
)

camera_title = create_label(
    left_panel,
    "LIVE VISION MONITORING",
    17,
    BLUE,
    True
)
camera_title.pack(anchor="w", pady=(5, 15))

# Camera status
camera_status = create_label(
    left_panel,
    "Camera: WAITING",
    12,
    YELLOW,
    True
)
camera_status.pack(anchor="w", pady=5)

# Camera preview container
camera_frame = tk.Frame(
    left_panel,
    bg="#111827",
    width=660,
    height=390,
    highlightbackground="#475569",
    highlightthickness=1
)
camera_frame.pack(
    fill="both",
    expand=True,
    pady=15
)
camera_frame.pack_propagate(False)

# Camera image
camera_image_label = tk.Label(
    camera_frame,
    text="Waiting for camera feed...",
    bg="#111827",
    fg=GREY,
    font=("Arial", 14)
)
camera_image_label.pack(
    fill="both",
    expand=True
)

# Vision detection information
vision_info = tk.Frame(
    left_panel,
    bg=CARD,
    padx=15,
    pady=12
)
vision_info.pack(
    fill="x",
    pady=10
)

vision_heading = create_label(
    vision_info,
    "VISION AI RESULTS",
    13,
    BLUE,
    True
)
vision_heading.pack(anchor="w", pady=(0, 8))

fire_label = create_label(
    vision_info,
    "Fire detected: Waiting",
    12,
    YELLOW
)
fire_label.pack(anchor="w", pady=4)

smoke_label = create_label(
    vision_info,
    "Smoke detected: Waiting",
    12,
    YELLOW
)
smoke_label.pack(anchor="w", pady=4)


# ==========================================
# RIGHT SIDE - AUDIO AND ALERTS
# ==========================================

right_panel = tk.Frame(
    main_panel,
    bg=PANEL,
    padx=15,
    pady=10
)
right_panel.grid(
    row=0,
    column=1,
    sticky="nsew"
)

# AUDIO MONITORING CARD
audio_card = tk.Frame(
    right_panel,
    bg=CARD,
    padx=18,
    pady=18
)
audio_card.pack(
    fill="x",
    pady=(5, 15)
)

audio_title = create_label(
    audio_card,
    "AUDIO MONITORING",
    16,
    BLUE,
    True
)
audio_title.pack(anchor="w", pady=(0, 15))

audio_status = create_label(
    audio_card,
    "Microphone: WAITING",
    12,
    YELLOW,
    True
)
audio_status.pack(anchor="w", pady=5)

sound_label = create_label(
    audio_card,
    "Top sounds: Waiting for data",
    12,
    WHITE
)
sound_label.pack(anchor="w", pady=8)

# FIREWATCH DECISION CARD
decision_card = tk.Frame(
    right_panel,
    bg=CARD,
    padx=18,
    pady=18
)
decision_card.pack(
    fill="x",
    pady=15
)

decision_title = create_label(
    decision_card,
    "FIREWATCH DECISION",
    16,
    BLUE,
    True
)
decision_title.pack(anchor="w", pady=(0, 15))

decision_label = create_label(
    decision_card,
    "Waiting for AI results...",
    13,
    YELLOW,
    True
)
decision_label.pack(
    anchor="w",
    fill="x",
    pady=5
)

# EMERGENCY ESCALATION CARD
emergency_card = tk.Frame(
    right_panel,
    bg=CARD,
    padx=18,
    pady=15
)
emergency_card.pack(
    fill="x",
    pady=15
)

emergency_title = create_label(
    emergency_card,
    "EMERGENCY RESPONSE STATUS",
    14,
    BLUE,
    True
)
emergency_title.pack(anchor="w", pady=(0, 10))

emergency_status_label = create_label(
    emergency_card,
    "Status: NORMAL MONITORING",
    12,
    GREEN,
    True
)
emergency_status_label.pack(anchor="w", pady=5)

emergency_timer_label = create_label(
    emergency_card,
    "Fire duration: 0 seconds",
    11,
    WHITE
)
emergency_timer_label.pack(anchor="w", pady=5)

# SYSTEM STATUS CARD
system_card = tk.Frame(
    right_panel,
    bg=CARD,
    padx=18,
    pady=18
)
system_card.pack(
    fill="x",
    pady=15
)

system_title = create_label(
    system_card,
    "SYSTEM INFORMATION",
    15,
    BLUE,
    True
)
system_title.pack(anchor="w", pady=(0, 12))

vision_system_label = create_label(
    system_card,
    "Vision AI: Waiting",
    11,
    YELLOW
)
vision_system_label.pack(anchor="w", pady=4)

audio_system_label = create_label(
    system_card,
    "Audio AI: Waiting",
    11,
    YELLOW
)
audio_system_label.pack(anchor="w", pady=4)

updated_label = create_label(
    system_card,
    "Last updated: --",
    10,
    GREY
)
updated_label.pack(anchor="w", pady=(15, 5))

# ALERT HISTORY CARD
history_card = tk.Frame(
    right_panel,
    bg=CARD,
    padx=18,
    pady=15
)
history_card.pack(
    fill="both",
    expand=True,
    pady=15
)

history_title = create_label(
    history_card,
    "RECENT ALERT HISTORY",
    15,
    BLUE,
    True
)
history_title.pack(anchor="w", pady=(0, 10))

history_text = tk.Text(
    history_card,
    height=8,
    bg="#111827",
    fg=WHITE,
    font=("Consolas", 9),
    relief="flat",
    wrap="word",
    padx=8,
    pady=8
)
history_text.pack(
    fill="both",
    expand=True
)
history_text.config(state="disabled")

# Footer
footer = tk.Label(
    root,
    text="FIREWATCH EDGE | Experimental monitoring prototype",
    bg=BG,
    fg=GREY,
    font=("Arial", 9)
)
footer.pack(pady=8)


# ==========================================
# CAMERA IMAGE UPDATE
# ==========================================

def update_camera():
    global camera_image_ref

    if not is_fresh("camera_frame.png", 15):
        camera_image_label.config(
            image="",
            text="Camera feed unavailable",
            fg=YELLOW
        )
        camera_image_ref = None
        return

    try:
        with Image.open("camera_frame.png") as source:
            image = source.convert("RGB")

            # Fit camera image into a 640 x 360 area
            image = ImageOps.fit(
                image,
                (640, 360),
                method=Image.Resampling.LANCZOS
            )

            camera_image_ref = ImageTk.PhotoImage(image)
            camera_image_label.config(
                image=camera_image_ref,
                text=""
            )

    except Exception as error:
        print("Camera preview error:", error)


# ==========================================
# ALERT HISTORY FUNCTIONS
# ==========================================

def record_event(event_type, details):
    """Append an event only when the monitoring state changes."""
    global last_event_state

    # Avoid writing the same state every dashboard refresh.
    if event_type == last_event_state:
        return

    file_exists = os.path.exists(HISTORY_FILE)

    try:
        with open(
            HISTORY_FILE,
            "a",
            newline="",
            encoding="utf-8"
        ) as file:
            writer = csv.writer(file)

            if not file_exists or os.path.getsize(HISTORY_FILE) == 0:
                writer.writerow(["Timestamp", "Event", "Details"])

            writer.writerow([
                time.strftime("%Y-%m-%d %H:%M:%S"),
                event_type,
                details
            ])

        last_event_state = event_type

    except OSError as error:
        print("History logging error:", error)


def refresh_history():
    """Show the five most recent events in the dashboard."""
    try:
        with open(
            HISTORY_FILE,
            "r",
            newline="",
            encoding="utf-8"
        ) as file:
            rows = list(csv.DictReader(file))

        recent_events = rows[-5:][::-1]

        history_text.config(state="normal")
        history_text.delete("1.0", tk.END)

        if not recent_events:
            history_text.insert(
                tk.END,
                "No monitoring events recorded yet."
            )

        for event in recent_events:
            history_text.insert(
                tk.END,
                f"{event.get('Timestamp', '')}\n"
                f"{event.get('Event', '')}\n"
                f"{event.get('Details', '')}\n"
                "--------------------------\n"
            )

        history_text.config(state="disabled")

    except FileNotFoundError:
        history_text.config(state="normal")
        history_text.delete("1.0", tk.END)
        history_text.insert(
            tk.END,
            "No monitoring events recorded yet."
        )
        history_text.config(state="disabled")

    except (OSError, csv.Error) as error:
        print("History display error:", error)


# ==========================================
# DASHBOARD REFRESH
# ==========================================

def update_dashboard():
    global last_alarm_state
    global fire_start_time, emergency_triggered
    vision = read_json("vision_result.json")
    audio = read_json("audio_result.json")

    # Check whether AI results are recent
    vision_ok = (
        vision is not None
        and is_fresh("vision_result.json", 15)
    )

    audio_ok = (
        audio is not None
        and is_fresh("audio_result.json", 15)
    )

    camera_ok = is_fresh("camera_frame.png", 15)

    # Update camera preview
    update_camera()

    # --------------------------------------
    # VISION RESULTS
    # --------------------------------------

    if vision_ok:
        fire = vision.get("fire_detected", False)
        smoke = vision.get("smoke_detected", False)

        fire_label.config(
            text=f"Fire detected: {fire}",
            fg=RED if fire else GREEN
        )

        smoke_label.config(
            text=f"Smoke detected: {smoke}",
            fg=RED if smoke else GREEN
        )

    else:
        fire_label.config(
            text="Fire: No fresh data",
            fg=YELLOW
        )

        smoke_label.config(
            text="Smoke: No fresh data",
            fg=YELLOW
        )

    # Camera status
    if vision_ok and camera_ok:
        camera_status.config(
            text="Camera: LIVE",
            fg=GREEN
        )

        vision_system_label.config(
            text="Vision AI: ONLINE",
            fg=GREEN
        )

    else:
        camera_status.config(
            text="Camera: OFFLINE / STALE",
            fg=YELLOW
        )

        vision_system_label.config(
            text="Vision AI: WAITING",
            fg=YELLOW
        )

    # --------------------------------------
    # AUDIO RESULTS
    # --------------------------------------

    if audio_ok:
        predictions = audio.get("top_predictions", [])

        top_sounds = [
            item.get("sound", "Unknown")
            for item in predictions[:3]
        ]

        audio_status.config(
            text="Microphone: LIVE",
            fg=GREEN
        )

        sound_label.config(
            text="Top sounds:\n" + ", ".join(top_sounds),
            fg=WHITE
        )

        audio_system_label.config(
            text="Audio AI: ONLINE",
            fg=GREEN
        )

    else:
        audio_status.config(
            text="Microphone: OFFLINE / STALE",
            fg=YELLOW
        )

        sound_label.config(
            text="Top sounds: No fresh data",
            fg=YELLOW
        )

        audio_system_label.config(
            text="Audio AI: WAITING",
            fg=YELLOW
        )

    # --------------------------------------
    # FIREWATCH DECISION
    # --------------------------------------

    
    # --------------------------------------
    # FIREWATCH DECISION AND SOUND ALARM
    # --------------------------------------

    global last_alarm_state

    visual_warning = (
        vision_ok
        and (
            vision.get("fire_detected", False)
            or vision.get("smoke_detected", False)
        )
    )

    # EMERGENCY ESCALATION TIMER

    fire_detected = (
        vision_ok
        and vision.get("fire_detected", False)
    )

    if fire_detected:

        if fire_start_time is None:
            fire_start_time = time.time()

        fire_duration = int(time.time() - fire_start_time)

        if fire_duration >= EMERGENCY_THRESHOLD:

            emergency_triggered = True

            emergency_status_label.config(
                text="CRITICAL: EMERGENCY ESCALATION INITIATED!",
                fg=RED
            )

            emergency_timer_label.config(
                text=f"Fire duration: {fire_duration} seconds",
                fg=RED
            )

        else:

            emergency_status_label.config(
                text="WARNING: FIRE PERSISTING - MONITORING",
                fg=YELLOW
            )

            emergency_timer_label.config(
                text=f"Fire duration: {fire_duration}/10 seconds",
                fg=YELLOW
            )

    else:

        fire_start_time = None
        emergency_triggered = False

        emergency_status_label.config(
            text="Status: NORMAL MONITORING",
            fg=GREEN
        )

        emergency_timer_label.config(
            text="Fire duration: 0 seconds",
            fg=WHITE
        )

    # Give visual warnings priority
    if visual_warning:

        decision = (
            "VISUAL WARNING!\n"
            "Fire or smoke evidence detected. "
            "Verify immediately."
        )

        decision_color = RED

        event_type = "VISUAL_WARNING"

        event_details = (
            f"Fire={vision.get('fire_detected')}, "
            f"Smoke={vision.get('smoke_detected')}"
        )

    elif not vision_ok or not audio_ok:

        decision = (
            "WAITING\n"
            "One or more AI inputs are unavailable."
        )

        decision_color = YELLOW

        event_type = "INPUT_UNAVAILABLE"

        event_details = (
            "Vision or audio input is missing or stale."
        )

    else:

        decision = (
            "NO FIRE EVIDENCE DETECTED\n"
            "Continue monitoring. This is not an all-clear."
        )

        decision_color = GREEN

        event_type = "MONITORING"

        event_details = (
            "No visual fire/smoke evidence detected."
        )

    # Play alarm only when a new visual warning starts
    if visual_warning and not last_alarm_state:

        winsound.Beep(1200, 800)

        print("FIREWATCH ALARM: Visual warning detected!")

    # Remember current alarm state
    last_alarm_state = visual_warning

    # Save event and refresh history
    record_event(event_type, event_details)

    refresh_history()

    # Update dashboard decision
    decision_label.config(
        text=decision,
        fg=decision_color
    )

    # --------------------------------------
    # LAST UPDATED TIME
    # --------------------------------------

    updated_label.config(
        text="Last updated: " + time.strftime("%H:%M:%S")
    )

    # Refresh every 2 seconds
    root.after(2000, update_dashboard)


# ==========================================
# START APPLICATION
# ==========================================

print("Starting FireWatch Edge Dashboard...")

update_dashboard()

root.mainloop()
