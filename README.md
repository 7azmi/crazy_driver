# DriveSafe AI - Driver Drowsiness Detection System

## Overview
DriveSafe AI is a real-time computer vision and decision-making system designed to detect driver fatigue and prevent accidents. Built for the DriveSafe AI Competition, this project utilizes a custom-trained YOLOv26 model to monitor facial features and an intelligent agent to classify drowsiness states.

## Key Features
* **Real-Time Feature Detection:** Tracks face, eyes, and mouth at 30+ FPS using YOLOv26.
* **Intelligent AI Decision Agent:** Evaluates time-thresholds (e.g., eyes closed > 2s) and repetition rules (e.g., frequent yawning) to classify driver state.
* **Three-Tier Alert System:** Dynamically shifts between `ALERT`, `SLIGHTLY DROWSY`, and `EMERGENCY` states.
* **Bonus - Voice Alert System:** Integrated Text-to-Speech (TTS) provides auditory warnings without freezing the video thread.
* **Bonus - Fatigue Dashboard:** A live visualizer graphs the driver's rolling fatigue score directly on the HUD.
* **Bonus - AI Explainer:** A natural language UI component explains exactly why the system triggered a specific alert.

## System Architecture
1. **Camera Input:** Standard webcam feed (cv2).
2. **Detection:** Custom YOLOv26 object detection model (`best.pt`).
3. **AI Agent:** Python logic tracking temporal states and yawning frequencies.
4. **Alert Output:** On-screen bounding boxes, dynamic text UI, and threaded audio alarms.

## Installation & Setup
1. Clone this repository: `git clone .................`
2. Create a virtual environment: `python -m venv venv`
3. Activate the environment: `.\venv\Scripts\activate`
4. Install dependencies: `pip install ultralytics opencv-python numpy pyttsx3`
5. Run the system: `python main.py`