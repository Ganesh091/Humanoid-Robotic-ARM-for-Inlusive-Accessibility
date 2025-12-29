import cv2
import mediapipe as mp
import time
import serial  # For serial communication

# Initialize MediaPipe Hands module
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
mp_drawing = mp.solutions.drawing_utils

# Set up serial communication (Update COM port and baud rate as per your Arduino setup)
# arduino = serial.Serial('COM5', 9600, timeout=1) # Replace 'COM3' with your Arduino's COM port
# time.sleep(2)  # Allow some time for the connection to establish

# Start capturing video
cap = cv2.VideoCapture(0)

def finger_state(landmarks):
    fingers = {}

    # Thumb
    fingers['Thumb'] = 'Extended' if landmarks[4].x < landmarks[2].x else 'Down'

    # Index Finger
    fingers['Index'] = 'Extended' if landmarks[8].y < landmarks[6].y else 'Down'

    # Middle Finger
    fingers['Middle'] = 'Extended' if landmarks[12].y < landmarks[10].y else 'Down'

    # Ring Finger
    fingers['Ring'] = 'Extended' if landmarks[16].y < landmarks[14].y else 'Down'

    # Pinky
    fingers['Pinky'] = 'Extended' if landmarks[20].y < landmarks[18].y else 'Down'

    return fingers

# Track last action time and last gesture
last_action_time = 0
last_gesture = None

def check_gestures(fingers):
    # Check specific gestures
    if fingers['Thumb'] == 'Extended' and all(fingers[f] == 'Down' for f in ['Index', 'Middle', 'Ring', 'Pinky']):
        return "Alright, OK!"

    if fingers['Thumb'] == 'Extended' and fingers['Index'] == 'Extended' and all(fingers[f] == 'Down' for f in ['Middle', 'Ring', 'Pinky']):
        return "Hello, Good Morning"

    if all(fingers[f] == 'Extended' for f in ['Thumb', 'Index', 'Middle']) and all(fingers[f] == 'Down' for f in ['Ring', 'Pinky']):
        return "Hello, How are you"

    if fingers['Index'] == 'Extended' and fingers['Middle'] == 'Extended' and all(fingers[f] == 'Down' for f in ['Thumb', 'Ring', 'Pinky']):
        return "I am fine"

    if fingers['Index'] == 'Extended' and all(fingers[f] == 'Down' for f in ['Thumb', 'Middle', 'Ring', 'Pinky']):
        return "I have a question"

    if fingers['Thumb'] == 'Extended' and fingers['Pinky'] == 'Extended' and all(fingers[f] == 'Down' for f in ['Index', 'Middle', 'Ring']):
        return "Call me"

    if all(fingers[f] == 'Extended' for f in ['Thumb', 'Index', 'Pinky']) and all(fingers[f] == 'Down' for f in ['Middle', 'Ring']):
        return "I like it"

    if fingers['Pinky'] == 'Extended' and fingers['Index'] == 'Extended' and all(fingers[f] == 'Down' for f in ['Thumb', 'Middle', 'Ring']):
        return "All the best"

    if fingers['Middle'] == 'Extended' and all(fingers[f] == 'Down' for f in ['Thumb', 'Index', 'Ring', 'Pinky']):
        return "I hate, insult"

    if all(fingers[f] == 'Extended' for f in ['Thumb', 'Index', 'Middle', 'Ring', 'Pinky']):
        return "Bye"

    if all(fingers[f] == 'Down' for f in ['Thumb', 'Index', 'Middle', 'Ring', 'Pinky']):
        return "Stop"

    return None

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb_frame)

    if result.multi_hand_landmarks:
        for landmarks in result.multi_hand_landmarks:
            mp_drawing.draw_landmarks(frame, landmarks, mp_hands.HAND_CONNECTIONS)
            fingers = finger_state(landmarks.landmark)

            # Detect and display gestures
            current_time = time.time()
            gesture = check_gestures(fingers)

            if gesture and gesture != last_gesture and (current_time - last_action_time) >= 2:
                print(gesture)
                # arduino.write((gesture + '\n').encode())  # Send gesture to Arduino
                time.sleep(0.1)  # Add a small delay to ensure communication stability
                last_gesture = gesture  # Update last gesture
                last_action_time = current_time  # Update last action time

            # Reset last gesture if no gesture is detected
            if not gesture:
                last_gesture = None

    cv2.imshow("Finger Recognition", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
# arduino.close()  # Close the serial port
cv2.destroyAllWindows()
