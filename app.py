from flask import Flask, render_template, Response
import cv2
import time
import threading
import pyttsx3
import numpy as np
from ultralytics import YOLO

app = Flask(__name__)

# --- VOICE ALERT SYSTEM ---
def play_voice_alert(message):
    def speak():
        engine = pyttsx3.init()
        engine.say(message)
        engine.runAndWait()
    threading.Thread(target=speak).start()

def generate_frames():
    print("Loading AI Model...")
    # 1. Load your actual trained model
    model = YOLO("Driver_Safety_Final.pt")
    
    cap = cv2.VideoCapture(0)
    
    drowsy_threshold = 2.0  
    yawn_threshold = 3      
    eyes_closed_start_time = None
    yawn_count = 0
    current_state = "ALERT"
    last_alert_time = 0  
    last_yawn_time = 0   
    fatigue_score = 0
    fatigue_history = [0] * 100  
    chatbot_message = "AI System Initializing..."

    while True:
        success, frame = cap.read()
        if not success:
            break
            
        # 2. Run the REAL AI Detection
        results = model(frame, conf=0.55)
        
        detected_class = "open_eye" # Default baseline
        
        # 3. Extract the detection and draw YOLO boxes
        for r in results:
            frame = r.plot() # Draws the bounding boxes on the video
            for box in r.boxes:
                cls_id = int(box.cls[0])
                detected_class = model.names[cls_id]
                break # Prioritize the first major detection

        # --- AI DECISION LOGIC ---
        if detected_class == "closed_eye":
            if eyes_closed_start_time is None:
                eyes_closed_start_time = time.time()
            
            closed_duration = time.time() - eyes_closed_start_time
            fatigue_score = min(100, int((closed_duration / drowsy_threshold) * 100))

            if closed_duration > drowsy_threshold:
                current_state = "DROWSY - EMERGENCY"
                chatbot_message = f"AI Decision: EMERGENCY triggered due to {closed_duration:.1f}s of eye closure."
                if (time.time() - last_alert_time) > 5:
                    play_voice_alert("Emergency. Severe drowsiness detected. Pull over safely.")
                    last_alert_time = time.time()
        else:
            eyes_closed_start_time = None 
            # This slowly lowers the fatigue score while eyes are open
            fatigue_score = max(0, fatigue_score - 2)
            
        if detected_class == "yawn":
            # LOWERED: Now it only waits 2 seconds between counting a new yawn
            if (time.time() - last_yawn_time) > 2: 
                yawn_count += 1
                last_yawn_time = time.time()
                fatigue_score = min(100, fatigue_score + 25) # Yawns now bump the score higher

        # LOWERED: Trigger "Slightly Drowsy" after just 2 yawns instead of 3
        if yawn_count >= 2 and "EMERGENCY" not in current_state:
             current_state = "SLIGHTLY DROWSY"
             chatbot_message = f"AI Decision: WARNING triggered by {yawn_count} accumulated yawns."
             if (time.time() - last_alert_time) > 10:
                 play_voice_alert(f"Warning. You have yawned {yawn_count} times. Please focus.")
                 last_alert_time = time.time()
             
        # THE FIX: Unlocked Recovery Logic
        if detected_class == "open_eye":
             # Once the fatigue score drains back to 0, completely reset the system
             if fatigue_score == 0: 
                 current_state = "ALERT"
                 chatbot_message = "AI Decision: Driver appears alert. No fatigue detected."
                 yawn_count = 0
             
        # --- DRAW DASHBOARD UI OVERLAY ---
        fatigue_history.append(fatigue_score)
        fatigue_history.pop(0)
        
        cv2.rectangle(frame, (10, 350), (210, 450), (0, 0, 0), -1)
        cv2.putText(frame, "Live Fatigue Score", (15, 365), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        points = [(10 + (i * 2), 440 - int((score / 100.0) * 70)) for i, score in enumerate(fatigue_history)]
        cv2.polylines(frame, [np.array(points)], False, (0, 255, 255), 2)

        color = (0, 255, 0) 
        if "SLIGHTLY" in current_state: color = (0, 165, 255) 
        elif "EMERGENCY" in current_state: color = (0, 0, 255) 

        cv2.putText(frame, f"State: {current_state}", (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 3)
        cv2.putText(frame, f"AI Vision: {detected_class}", (20, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(frame, f"Yawn Count: {yawn_count}", (20, 130), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(frame, chatbot_message, (10, 470), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 2)

        # Encode the frame into jpeg to send to the browser
        ret, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()
        
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == "__main__":
    print("SERVER ONLINE. Connect your phone to the same Wi-Fi.")
    app.run(host='0.0.0.0', port=5000, debug=False)