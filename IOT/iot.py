import cv2
import mediapipe as mp
import requests
import time
import threading
import tkinter as tk
from tkinter import ttk

# --- ESP8266 Configuration ---
ESP_IP = "http://192.168.218.64"

# --- Mediapipe Setup ---
mpHands = mp.solutions.hands
hands = mpHands.Hands(max_num_hands=1, min_detection_confidence=0.7)
mpDraw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)
tip_ids = [4, 8, 12, 16, 20]
prev_state = [0, 0, 0, 0, 0]
fingers = [0, 0, 0, 0, 0]
gesture_msg = ""

# --- GUI Setup ---
root = tk.Tk()
root.title("🤖 Smart Gesture LED Controller")
root.geometry("380x460")
root.configure(bg="#0E0E0E")

# --- Style Setup ---
style = ttk.Style()
style.configure("TLabel", background="#0E0E0E", foreground="white", font=("Segoe UI", 12))
style.configure("Title.TLabel", font=("Segoe UI", 16, "bold"), foreground="#00E5FF")

# --- Title ---
title = ttk.Label(root, text="Gesture LED Dashboard", style="Title.TLabel")
title.pack(pady=15)

# --- LED Panels ---
led_frames = []
led_labels = []
for i in range(5):
    frame = tk.Frame(root, bg="#1A1A1A", padx=12, pady=8, highlightbackground="#2E2E2E", highlightthickness=1)
    frame.pack(pady=8, fill="x", padx=15)
    label = tk.Label(frame, text=f"LED {i+1}: OFF", font=("Segoe UI", 13, "bold"), bg="#1A1A1A", fg="#FF4444")
    label.pack(side="left", padx=10)
    led_labels.append(label)
    led_frames.append(frame)

# --- Status Label ---
status_label = ttk.Label(root, text="🕹 Waiting for gesture...", font=("Segoe UI", 12))
status_label.pack(pady=20)

# --- ESP Connection Indicator ---
esp_status = ttk.Label(root, text="ESP8266: Not Connected", font=("Segoe UI", 10))
esp_status.pack()

def update_esp_status(connected):
    if connected:
        esp_status.config(text="ESP8266: Connected ✅", foreground="#00FF99")
    else:
        esp_status.config(text="ESP8266: Not Connected ❌", foreground="#FF6666")

def update_led_gui(i, state):
    led_labels[i].config(
        text=f"LED {i+1}: {'ON' if state else 'OFF'}",
        fg="#00FF66" if state else "#FF4444"
    )

def update_status(msg):
    status_label.config(text=f"💡 {msg}")

# --- ESP Connection Check ---
def check_esp_connection():
    try:
        requests.get(f"{ESP_IP}/status", timeout=0.5)
        update_esp_status(True)
        return True
    except:
        update_esp_status(False)
        return False


# --- Gesture Detection Loop ---
def gesture_loop():
    global prev_state, gesture_msg
    connected = check_esp_connection()

    while True:
        success, img = cap.read()
        if not success:
            continue

        img = cv2.flip(img, 1)
        imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        result = hands.process(imgRGB)

        if result.multi_hand_landmarks:
            for hand_idx, handLms in enumerate(result.multi_hand_landmarks):
                lmList = []
                for id, lm in enumerate(handLms.landmark):
                    h, w, _ = img.shape
                    lmList.append((int(lm.x * w), int(lm.y * h)))

                if lmList:
                    # Detect Left / Right Hand
                    if result.multi_handedness:
                        hand_label = result.multi_handedness[hand_idx].classification[0].label
                    else:
                        hand_label = "Right"

                    # --- Thumb Detection ---
                    if hand_label == "Right":
                        fingers[0] = 1 if lmList[tip_ids[0]][0] > lmList[tip_ids[0]-1][0] else 0
                    else:
                        fingers[0] = 1 if lmList[tip_ids[0]][0] < lmList[tip_ids[0]-1][0] else 0

                    # --- Other Fingers ---
                    for id in range(1, 5):
                        fingers[id] = 1 if lmList[tip_ids[id]][1] < lmList[tip_ids[id]-2][1] else 0

                    total_fingers = sum(fingers)
                    if total_fingers == 5:
                        gesture_msg = "All LEDs ON ✋"
                    elif total_fingers == 0:
                        gesture_msg = "All LEDs OFF ✊"
                    else:
                        gesture_msg = f"{total_fingers} LED(s) Active 🖐"

                    # --- Update LEDs + ESP ---
                    for i in range(5):
                        if fingers[i] != prev_state[i]:
                            state = "on" if fingers[i] else "off"
                            try:
                                requests.get(f"{ESP_IP}/led{i+1}/{state}", timeout=0.3)
                                connected = True
                            except:
                                connected = False
                            update_esp_status(connected)
                            prev_state[i] = fingers[i]
                            update_led_gui(i, fingers[i])
                            update_status(gesture_msg)
                            time.sleep(0.1)

                mpDraw.draw_landmarks(img, handLms, mpHands.HAND_CONNECTIONS)

            # Display Hand Label
            cv2.putText(img, f"Detected: {hand_label} Hand", (10, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)

        # --- LED Circles Overlay ---
        for i, state in enumerate(prev_state):
            color = (0, 255, 0) if state else (0, 0, 255)
            center = (550, 100 + i * 70)
            cv2.circle(img, center, 25, color, -1)
            cv2.putText(img, f"LED {i+1}", (590, 110 + i * 70),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

        # --- Gesture Message ---
        cv2.putText(img, gesture_msg, (10, 440),
                    cv2.FONT_HERSHEY_DUPLEX, 1.0, (0, 255, 255), 2)

        cv2.imshow("🤖 Gesture Control View", img)
        if cv2.waitKey(1) & 0xFF == 27:  # ESC
            break

    cap.release()
    cv2.destroyAllWindows()
    root.quit()


# --- Run Gesture Thread ---
thread = threading.Thread(target=gesture_loop, daemon=True)
thread.start()

root.mainloop()
