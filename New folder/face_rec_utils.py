import face_recognition
import cv2
import numpy as np
import os
import json
import csv
from datetime import datetime

# --- Configuration ---
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ATTENDANCE_FOLDER = os.path.join(SCRIPT_DIR, 'attendance')
ENCODINGS_PATH = os.path.join(SCRIPT_DIR, 'face_encodings.json')
STUDENTS_PATH = os.path.join(SCRIPT_DIR, 'students.json')

# --- Helper Functions ---

def ensure_folders():
    """Ensures that all necessary folders exist."""
    os.makedirs(ATTENDANCE_FOLDER, exist_ok=True)

def load_student_data():
    """Loads the student data from the JSON file."""
    if os.path.exists(STUDENTS_PATH):
        with open(STUDENTS_PATH, 'r') as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return {}
    return {}

def save_student_data(data):
    """Saves the student data to the JSON file."""
    with open(STUDENTS_PATH, 'w') as f:
        json.dump(data, f, indent=4)

def load_encodings():
    """Loads face encodings from the JSON file."""
    if os.path.exists(ENCODINGS_PATH):
        with open(ENCODINGS_PATH, 'r') as f:
            try:
                # JSON stores lists as lists, so we convert inner lists to numpy arrays
                data = json.load(f)
                for name, encodings in data.items():
                    data[name] = [np.array(enc) for enc in encodings]
                return data
            except json.JSONDecodeError:
                return {}
    return {}

def save_encodings(data):
    """Saves face encodings to the JSON file."""
    with open(ENCODINGS_PATH, 'w') as f:
        # Convert numpy arrays to lists for JSON serialization
        serializable_data = {}
        for name, encodings in data.items():
            serializable_data[name] = [enc.tolist() for enc in encodings]
        json.dump(serializable_data, f, indent=4)

# --- Core Face Recognition Functions ---

def register_face(name, student_id):
    """
    Registers a new user by capturing 5 face samples manually.
    """
    ensure_folders()
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return False

    known_encodings = load_encodings()
    user_encodings = []
    sample_count = 0

    while sample_count < 5:
        ret, frame = cap.read()
        if not ret:
            print("Error: Failed to capture frame.")
            break

        # Display instructions on the frame
        text = f"Press 'c' to capture image {sample_count + 1}/5"
        cv2.putText(frame, text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.imshow("Registration - Press 'q' to quit", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('c'):
            # Convert the image from BGR color (which OpenCV uses) to RGB color
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Find all the faces and face encodings in the current frame
            face_locations = face_recognition.face_locations(rgb_frame)
            
            if len(face_locations) == 1:
                # Get the single face encoding
                new_encoding = face_recognition.face_encodings(rgb_frame, face_locations)[0]
                user_encodings.append(new_encoding)
                sample_count += 1
                print(f"Successfully captured image {sample_count}/5.")
                # Flash a success message on the screen
                success_frame = frame.copy()
                cv2.putText(success_frame, "Success!", (150, 250), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 0), 3)
                cv2.imshow("Registration - Press 'q' to quit", success_frame)
                cv2.waitKey(500) # Display success for 500ms
            elif len(face_locations) == 0:
                print("Error: No face detected. Please position yourself clearly in the frame.")
            else:
                print("Error: Multiple faces detected. Only one person should be in the frame.")

    cap.release()
    cv2.destroyAllWindows()

    if sample_count == 5:
        known_encodings[name] = user_encodings
        save_encodings(known_encodings)
        
        student_data = load_student_data()
        student_data[name] = {"student_id": student_id}
        save_student_data(student_data)
        
        print(f"\n{name} has been registered successfully with 5 samples.")
        return True
    else:
        print("\nRegistration was not completed. No changes were saved.")
        return False

def mark_attendance(student_name, student_id):
    """
    Records a student's attendance in a CSV file for the current day.
    """
    date_str = datetime.now().strftime('%Y-%m-%d')
    time_str = datetime.now().strftime('%H:%M:%S')
    attendance_file = os.path.join(ATTENDANCE_FOLDER, f'attendance_{date_str}.csv')

    file_exists = os.path.isfile(attendance_file)
    
    if file_exists:
        with open(attendance_file, 'r', newline='') as f:
            reader = csv.reader(f)
            for row in reader:
                if row and len(row) > 1 and row[1] == student_name:
                    return

    with open(attendance_file, 'a', newline='') as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(['Timestamp', 'Name', 'StudentID'])
        writer.writerow([time_str, student_name, student_id])
    print(f"Attendance marked for {student_name} at {time_str}")

def recognize_faces():
    """
    Starts the webcam to recognize faces and mark attendance using the new model.
    """
    known_encodings_data = load_encodings()
    if not known_encodings_data:
        print("No faces are registered. Please register users first.")
        return

    student_data = load_student_data()
    
    # Create arrays of known face encodings and their names
    known_face_encodings = []
    known_face_names = []
    for name, encodings in known_encodings_data.items():
        for encoding in encodings:
            known_face_encodings.append(encoding)
            known_face_names.append(name)

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return

    print("\nStarting attendance system. Press 'q' to quit.")
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Resize frame for faster processing and convert to RGB
        small_frame = cv2.resize(frame, (0, 0), fx=0.5, fy=0.5)
        rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

        # Find all faces and their encodings in the current frame
        face_locations = face_recognition.face_locations(rgb_small_frame)
        face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)

        for face_encoding, face_location in zip(face_encodings, face_locations):
            # See if the face is a match for the known face(s)
            distances = face_recognition.face_distance(known_face_encodings, face_encoding)
            
            name = "Unknown"
            color = (0, 0, 255) # Red for unknown
            
            # If we have distances, find the best match
            if len(distances) > 0:
                best_match_index = np.argmin(distances)
                # A typical threshold for face_recognition is 0.6
                if distances[best_match_index] < 0.55:
                    name = known_face_names[best_match_index]
                    color = (0, 255, 0) # Green for recognized
                    
                    # Mark attendance
                    student_id = student_data.get(name, {}).get('student_id', 'N/A')
                    mark_attendance(name, student_id)

            # Scale back up face locations since the frame we detected in was scaled
            top, right, bottom, left = face_location
            top *= 2
            right *= 2
            bottom *= 2
            left *= 2

            # Draw a box around the face and display the name
            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
            cv2.putText(frame, name, (left, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)

        cv2.imshow("Attendance System - Press 'q' to quit", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
