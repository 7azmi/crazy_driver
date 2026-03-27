import cv2
import time
import pyttsx3
import threading
import numpy as np

# --- VOICE ALERT SYSTEM ---
def play_voice_alert(message):
    """Plays a voice warning in the background."""
    def speak():
        engine = pyttsx3.init()
        engine.say(message)
        engine.runAndWait()
    
    thread = threading.Thread(target=speak)
    thread.start()

def main():
    print("Initializing DriveSafe AI System (Simulation Mode)...")
    
    drowsy_threshold = 2.0  
    yawn_threshold = 3      
    
    eyes_closed_start_time = None
    yawn_count = 0
    current_state = "ALERT"
    simulated_class = "open_eye"
    
    last_alert_time = 0  
    
    # --- FATIGUE DASHBOARD VARIABLES ---
    fatigue_score = 0
    fatigue_history = [0] * 100  
    
    # --- AI CHATBOT EXPLAINER ---
    chatbot_message = "AI is monitoring driver state."

    cap = cv2.VideoCapture(0)
    print("System Active. Press 'q' to quit.")
    print("SIMULATION KEYS: 'o' (open), 'c' (closed), 'y' (yawn)")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # KEYBOARD SIMULATION
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('c'):
            simulated_class = "closed_eye"
        elif key == ord('o'):
            simulated_class = "open_eye"
        elif key == ord('y'):
            simulated_class = "yawn"
            yawn_count += 1  
            fatigue_score = min(100, fatigue_score + 15) # Yawns instantly spike the score

        # AI DECISION AGENT LOGIC
        if simulated_class == "closed_eye":
            if eyes_closed_start_time is None:
                eyes_closed_start_time = time.time()
            
            # Calculate dynamic fatigue score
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
            # Slowly reduce fatigue score when eyes are open
            fatigue_score = max(0, fatigue_score - 2)
            
        if yawn_count >= yawn_threshold and "EMERGENCY" not in current_state:
             current_state = "SLIGHTLY DROWSY"
             chatbot_message = f"AI Decision: WARNING triggered by {yawn_count} accumulated yawns."
             if (time.time() - last_alert_time) > 10:
                 play_voice_alert(f"Warning. You have yawned {yawn_count} times. Please focus.")
                 last_alert_time = time.time()
             
        # --- THE FIX: HARD RESET WHEN EYES OPEN ---
        if simulated_class == "open_eye":
             current_state = "ALERT"
             chatbot_message = "AI Decision: Driver appears alert. No fatigue detected."
             yawn_count = 0  

        # --- DRAW FATIGUE DASHBOARD GRAPH ---
        fatigue_history.append(fatigue_score)
        fatigue_history.pop(0)
        
        # Graph UI Background
        cv2.rectangle(frame, (10, 350), (210, 450), (0, 0, 0), -1)
        cv2.putText(frame, "Live Fatigue Score", (15, 365), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Draw the rolling line graph
        points = []
        for i, score in enumerate(fatigue_history):
            x = 10 + (i * 2)
            y = 440 - int((score / 100.0) * 70)
            points.append((x, y))
        cv2.polylines(frame, [np.array(points)], False, (0, 255, 255), 2)

        # UI OVERLAYS
        color = (0, 255, 0) 
        if "SLIGHTLY" in current_state: color = (0, 165, 255) 
        elif "EMERGENCY" in current_state: color = (0, 0, 255) 

        cv2.putText(frame, f"State: {current_state}", (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 3)
        cv2.putText(frame, f"Simulated Vision: {simulated_class}", (20, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(frame, f"Yawn Count: {yawn_count}", (20, 130), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Draw Chatbot Explainer Message at the bottom
        cv2.putText(frame, chatbot_message, (10, 470), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 2)
        
        cv2.imshow("DriveSafe AI - Drowsiness Monitor", frame)

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()