import cv2
import os
import csv
from datetime import datetime
import json

# Import the new core functions from face_rec_utils.py
from face_rec_utils import (
    register_face, 
    recognize_faces,
    ensure_folders,
    load_student_data,
    ATTENDANCE_FOLDER
)

# --- Main Application Functions ---

def register_new_user_flow():
    """
    Handles the user interaction for registering a new student.
    """
    name = input("Enter student's name: ")
    student_id = input(f"Enter {name}'s student ID: ")

    if not name or not student_id:
        print("Error: Name and Student ID cannot be empty.")
        return

    # Check if user already exists
    students = load_student_data()
    if name in students:
        print(f"Error: A student with the name '{name}' is already registered.")
        return

    if register_face(name, student_id):
        print("Registration complete.")
    else:
        print("Could not complete the registration.")

def check_attendance_flow():
    """
    Handles the user interaction for checking today's attendance.
    """
    ensure_folders()
    date_str = datetime.now().strftime('%Y-%m-%d')
    attendance_file = os.path.join(ATTENDANCE_FOLDER, f'attendance_{date_str}.csv')

    if not os.path.exists(attendance_file):
        print("No attendance has been recorded for today.")
        return

    print(f"\n--- Attendance for {date_str} ---")
    print(f"{ 'Name':<20} {'Student ID':<15} {'Time':<10}")
    print("-" * 45)

    with open(attendance_file, 'r', newline='') as f:
        reader = csv.reader(f)
        header = next(reader, None) # Skip header
        if not header:
            print("Attendance file is empty.")
            return
            
        for row in reader:
            if row:
                time_str, name, student_id = row
                print(f"{name:<20} {student_id:<15} {time_str:<10}")
    print("-" * 45)


# --- Main Menu ---

def main():
    """
    The main function that runs the attendance system menu.
    """
    while True:
        print("\n--- Face Recognition Attendance System ---")
        print("1. Register New Student")
        print("2. Mark Attendance")
        print("3. Check Today's Attendance")
        print("4. Exit")
        choice = input("Enter your choice: ")

        if choice == '1':
            register_new_user_flow()
        elif choice == '2':
            recognize_faces()
        elif choice == '3':
            check_attendance_flow()
        elif choice == '4':
            print("Exiting the system.")
            break
        else:
            print("Invalid choice. Please enter a number from 1 to 4.")

if __name__ == "__main__":
    # Ensure all necessary folders exist on startup
    ensure_folders()
    main()