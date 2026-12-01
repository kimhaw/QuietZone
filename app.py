
from flask import Flask, render_template, request
import sqlite3

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("academic_form.html")

@app.route("/records")
def show_records():
    conn = sqlite3.connect("quietzone.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM academic_records")
    records = cursor.fetchall()

    conn.close()

    return render_template("academic_records.html", records=records)

@app.route("/submit", methods=["POST"])
def submit():
    subject = request.form["subject_name"]
    record_type = request.form["record_type"]
    score = request.form["score"]
    weightage = request.form["weightage"]
    grade = request.form["grade"]
    semester = request.form["semester"]

    conn = sqlite3.connect("quietzone.db")
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO academic_records
    (subject_name, record_type, score, grade, semester, weightage)
    VALUES (?, ?, ?, ?, ?, ?)
    """, (subject, record_type, score, grade, semester, weightage))

    conn.commit()
    conn.close()

    return "Academic record saved successfully!"

if __name__ == "__main__":
    app.run(debug=True, port=5001)
