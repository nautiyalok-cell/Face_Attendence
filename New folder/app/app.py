from flask import Flask, render_template, jsonify, request
from pathlib import Path
import json, cv2, numpy as np, face_recognition, csv
from datetime import datetime
import threading, sys

ROOT = Path(__file__).resolve().parents[1]
FACES = ROOT / "faces"
ATT = ROOT / "attendance"
STUDENTS = ROOT / "students.json"
ENCODINGS = ROOT / "face_encodings.json"

app = Flask(__name__, static_folder="static", template_folder="templates")

FACES.mkdir(exist_ok=True)
ATT.mkdir(exist_ok=True)


# ---------------------- ATTENDANCE LOADER ----------------------

def load_today_attendance():
    date_str = datetime.now().strftime('%Y-%m-%d')
    file = ATT / f"attendance_{date_str}.csv"
    if not file.exists():
        return None

    rows = []
    with file.open() as f:
        reader = csv.reader(f)
        next(reader, None)
        for time, name, sid in reader:
            rows.append({"time": time, "name": name, "student_id": sid})

    return {"rows": rows}


# ---------------------- HOME ----------------------

@app.route("/")
def index():
    return render_template("index.html", attendance=load_today_attendance())


@app.route("/attendance.json")
def attendance_json():
    return jsonify(load_today_attendance() or {})


# ---------------------- REGISTER PAGE ----------------------

@app.route("/register")
def register():
    return render_template("register.html")


# ---------------------- SAVE FACE IMAGE ----------------------

@app.route("/save_face", methods=["POST"])
def save_face():
    name = request.form.get("name")
    sid = request.form.get("student_id")

    if not name or not sid:
        return jsonify({"status": "error", "msg": "Missing fields"})

    if "image" not in request.files:
        return jsonify({"status": "error", "msg": "No image"})

    file = request.files["image"]
    data = file.read()
    arr = np.frombuffer(data, np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)

    fname = f"{name}.{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.jpg"
    cv2.imwrite(str(FACES / fname), img)

    return jsonify({"status": "saved", "file": fname})


# ---------------------- FINAL SUBMIT FORM ----------------------

@app.route("/register", methods=["POST"])
def register_submit():
    name = request.form.get("name")
    sid = request.form.get("student_id")

    if not name or not sid:
        return jsonify({"error": "Missing fields"})

    # Load or create students.json
    students = {}
    if STUDENTS.exists():
        students = json.loads(STUDENTS.read_text())

    students[name] = {"student_id": sid}
    STUDENTS.write_text(json.dumps(students, indent=4))

    # Extract encodings from images
    face_files = [f for f in FACES.iterdir() if f.name.startswith(name + ".")]
    enc_list = []

    for img_path in face_files:
        img = face_recognition.load_image_file(img_path)
        enc = face_recognition.face_encodings(img)
        if len(enc):
            enc_list.append(enc[0].tolist())

    # Load or create encodings
    encodings = {}
    if ENCODINGS.exists():
        encodings = json.loads(ENCODINGS.read_text())

    encodings[name] = enc_list
    ENCODINGS.write_text(json.dumps(encodings, indent=4))

    return jsonify({"status": "success", "msg": "Registered successfully!"})


# ---------------------- LIVE FRAME RECOGNITION ----------------------

@app.route('/recognize_frame', methods=['POST'])
def recognize_frame():
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'no_image'})

        data = request.files['image'].read()
        arr = np.frombuffer(data, np.uint8)
        frame = cv2.imdecode(arr, cv2.IMREAD_COLOR)
        if frame is None:
            return jsonify({'error': 'invalid_image'})

        # Load encodings
        if not ENCODINGS.exists():
            return jsonify({"matches": []})

        enc_data = json.loads(ENCODINGS.read_text())
        students = json.loads(STUDENTS.read_text())

        known_enc = []
        known_names = []

        for nm, encs in enc_data.items():
            for e in encs:
                known_enc.append(np.array(e))
                known_names.append(nm)

        small = cv2.resize(frame, (0,0), fx=0.5, fy=0.5)
        rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)

        face_locs = face_recognition.face_locations(rgb)
        face_encs = face_recognition.face_encodings(rgb, face_locs)

        matches = []

        for fe in face_encs:
            dist = face_recognition.face_distance(known_enc, fe)
            if len(dist) == 0:
                continue
            best = np.argmin(dist)
            name = "Unknown"

            if dist[best] < 0.55:
                name = known_names[best]
                sid = students.get(name, {}).get("student_id", "N/A")
                mark_attendance(name, sid)

            matches.append({"name": name})

        return jsonify({"matches": matches})

    except Exception as e:
        return jsonify({"error": str(e)})


# ---------------------- MARK ATTENDANCE ----------------------

def mark_attendance(name, sid):
    date = datetime.now().strftime('%Y-%m-%d')
    file = ATT / f"attendance_{date}.csv"

    # read
    existing = set()
    if file.exists():
        with file.open() as f:
            reader = csv.reader(f)
            next(reader, None)
            for t, n, s in reader:
                existing.add(n)

    if name in existing:
        return

    # write
    with file.open("a", newline="") as f:
        writer = csv.writer(f)
        if f.tell() == 0:
            writer.writerow(["time", "name", "student_id"])
        writer.writerow([datetime.now().strftime("%H:%M:%S"), name, sid])

@app.route("/register_student", methods=["POST"])
def register_student():
    name = request.form.get("name")
    sid = request.form.get("student_id")

    if not name or not sid:
        return jsonify({"status": "error", "error": "Missing name or student_id"})

    if "images" not in request.files:
        return jsonify({"status": "error", "error": "No images received"})

    # ---------- SAVE STUDENTS.JSON ----------
    students = {}
    if STUDENTS.exists():
        students = json.loads(STUDENTS.read_text())

    students[name] = {"student_id": sid}
    STUDENTS.write_text(json.dumps(students, indent=4))


    # ---------- SAVE ALL IMAGES ----------
    files = request.files.getlist("images")
    saved_paths = []

    for file in files:
        data = file.read()
        arr = np.frombuffer(data, np.uint8)
        img = cv2.imdecode(arr, cv2.IMREAD_COLOR)

        if img is None:
            continue

        fname = f"{name}_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.jpg"
        cv2.imwrite(str(FACES / fname), img)
        saved_paths.append(FACES / fname)

    # ---------- EXTRACT FACE ENCODINGS ----------
    enc_list = []

    for img_path in saved_paths:
        img = face_recognition.load_image_file(img_path)
        enc = face_recognition.face_encodings(img)

        if len(enc):
            enc_list.append(enc[0].tolist())

    if len(enc_list) == 0:
        return jsonify({"status": "error", "error": "No face detected in images"})


    # ---------- STORE IN ENCODINGS FILE ----------
    encodings = {}
    if ENCODINGS.exists():
        encodings = json.loads(ENCODINGS.read_text())

    encodings[name] = enc_list
    ENCODINGS.write_text(json.dumps(encodings, indent=4))


    return jsonify({"status": "success", "msg": "Student registered successfully!"})

# ---------------------- RUN ----------------------

if __name__ == "__main__":
    app.run(debug=True, port=5000)
