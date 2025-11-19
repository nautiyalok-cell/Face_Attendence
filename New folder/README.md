# Terminal-Based Attendance System using Face Recognition

This project is a terminal-based attendance system that uses face recognition to mark attendance.

## Features

- **Terminal Interface:** All operations are performed through a simple command-line interface.
- **User Registration:** Register new users with their name and Student ID.
- **Face Capture:** Captures and saves user faces via webcam for training.
- **Model Training:** Trains a face recognition model based on the registered users.
- **Real-time Recognition:** Runs a live webcam feed to detect and recognize users.
- **Daily Attendance Logs:** Automatically creates a new CSV file for each day's attendance, containing the user's name, ID, and a timestamp.

## Project Structure

```
OnlineAttendanceSystem/
├── run_attendance.py         # Main application script
├── requirements.txt        # Python dependencies
├── students.json           # Stores registered student data
├── faces/                  # Directory to store user face images
├── model/                  # Directory to store the trained model
│   ├── face_model.yml
│   └── label_map.json
└── attendance/             # Directory to store daily attendance CSV files
    └── attendance_YYYY-MM-DD.csv
```

## Setup and Installation

1.  **Navigate to the project directory:**
    ```bash
    cd c:\Users\mohit\OneDrive\Documents\00_CODE\90_02____PROJECT_BASED_LEARNING\III_Sem\09_ALOK\OnlineAttendanceSystem
    ```

2.  **Create a virtual environment (recommended):**
    ```bash
    python -m venv venv
    venv\Scripts\activate
    ```

3.  **Install the dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

## How to Use

Run the main application script from your terminal:

```bash
python run_attendance.py
```

This will present you with a menu of options:

1.  **Register New User:**
    - Select this option to register a new person.
    - You will be prompted to enter their `name` and `student ID`.
    - A webcam window will open. Position the user's face and press `c` to capture their image.
    - The model will be automatically retrained after registration.

2.  **Train Model:**
    - You can run this manually to retrain the recognition model using all the images in the `faces` folder.

3.  **Run Attendance System:**
    - This starts the live attendance process.
    - A webcam feed will be displayed.
    - When a registered user is recognized, their attendance will be logged in the corresponding daily CSV file inside the `attendance` folder.
    - Press `q` to quit the attendance system.

4.  **Exit:**
    - Exits the application.

## Optional: Local Web UI

A small Flask-based web UI is included under the `web/` folder. It provides a simple interface to view today's attendance CSV and quick instructions for running the terminal app (camera operations must still be run from the terminal).

Run the web UI locally:

```powershell
python -m pip install -r requirements.txt
python "web/app.py"

# Then open http://127.0.0.1:5000 in your browser
```

Notes:
- The web UI only reads the attendance CSV for today (no camera access).
- Use the terminal app (`run_attendance.py`) to register users or start live attendance (options 1 and 2 in the menu).

### Start recognition from the web UI (optional)

You can start the webcam-based recognition from the web UI by clicking the **Start Recognition** button on the index page. Important notes:

- The recognition code runs on the machine where Flask is launched and will open an OpenCV window that uses your webcam.
- Press `q` in the OpenCV window to stop recognition.
- Avoid running Flask with the reloader (the app already disables it when launched via `web/app.py`).
- Starting recognition from the web UI is equivalent to running option 2 from the terminal app; the terminal app is still recommended for interactive workflows like registration.