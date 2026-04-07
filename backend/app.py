from flask import Flask, request, jsonify
from flask_cors import CORS
from PIL import Image
import pytesseract
import io
import re

# 🔧 Fix Tesseract path
pytesseract.pytesseract.tesseract_cmd = "/usr/bin/tesseract"

app = Flask(__name__)
CORS(app)

# -------------------- CLEAN TEXT --------------------

def clean_text(text):
    lines = text.split("\n")

    cleaned = []
    for line in lines:
        line = line.strip()

        if not line:
            continue

        if any(word in line for word in [
            "Break", "Lunch", "Assembly",
            "Timetable", "Grade"
        ]):
            continue

        if len(line) < 5:
            continue

        cleaned.append(line)

    return cleaned


# -------------------- FIX SUBJECTS --------------------

def fix_subjects(subjects):
    fixed = []
    i = 0

    while i < len(subjects):

        # merge "que" + "rammar"
        if subjects[i] == "que" and i + 1 < len(subjects):
            fixed.append("Grammar")
            i += 2
            continue

        # merge Physical + Training
        if (
            subjects[i] == "Physical"
            and i + 1 < len(subjects)
            and subjects[i + 1] == "Training"
        ):
            fixed.append("Physical Training")
            i += 2
            continue

        fixed.append(subjects[i])
        i += 1

    return fixed


# -------------------- EXTRACT TIME --------------------

def extract_time_slots(lines):
    for line in lines:
        if re.search(r"\d{1,2}:\d{2}-\d{1,2}:\d{2}", line):
            return re.findall(r"\d{1,2}:\d{2}-\d{1,2}:\d{2}", line)
    return []


# -------------------- PARSE TIMETABLE --------------------

def parse_timetable(lines):
    timetable = []
    days = ["MON", "TUE", "WED", "THU", "FRI"]

    time_slots = extract_time_slots(lines)

    for line in lines:
        if any(line.startswith(day) for day in days):

            line = line.replace("|", " ")
            parts = line.split()

            day = parts[0]

            subjects = []

            for word in parts[1:]:
                if word in ["|", ":", ";"]:
                    continue
                if len(word) == 1:
                    continue

                word = word.replace("}", "").replace("{", "")
                subjects.append(word)

            subjects = fix_subjects(subjects)

            for i in range(min(len(subjects), len(time_slots))):
                timetable.append({
                    "day": day,
                    "time": time_slots[i],
                    "subject": subjects[i]
                })

    return timetable


# -------------------- STRUCTURE FOR UI --------------------

def structure_for_ui(parsed, time_slots):
    table = {}

    for item in parsed:
        day = item["day"]

        if day not in table:
            table[day] = []

        table[day].append(item["subject"])

    return {
        "time_slots": time_slots,
        "timetable": table
    }


# -------------------- ROUTES --------------------

@app.route("/")
def home():
    return "Backend running"


@app.route("/ocr", methods=["POST"])
def ocr():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    try:
        file = request.files["file"]
        image = Image.open(io.BytesIO(file.read()))

        # OCR
        raw_text = pytesseract.image_to_string(image)

        # Processing
        lines = clean_text(raw_text)
        time_slots = extract_time_slots(lines)
        parsed = parse_timetable(lines)

        structured = structure_for_ui(parsed, time_slots)

        return jsonify({
            "success": True,
            "data": structured
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


# -------------------- RUN --------------------

if __name__ == "__main__":
    app.run(debug=True)