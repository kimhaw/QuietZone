
from flask import Flask, render_template, request, redirect, url_for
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
    score = float(request.form["score"])
    weightage = float(request.form["weightage"])
    grade = request.form["grade"]
    semester = request.form["semester"]

    if score < 0 or score > 100:
        return "Error: Score must be between 0 and 100."

    if weightage < 0 or weightage > 100:
        return "Error: Weightage must be between 0 and 100."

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


@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_record(id):
    conn = sqlite3.connect("quietzone.db")
    cursor = conn.cursor()

    if request.method == "POST":
        subject = request.form["subject_name"]
        record_type = request.form["record_type"]
        score = float(request.form["score"])
        weightage = float(request.form["weightage"])
        grade = request.form["grade"]
        semester = request.form["semester"]

        if score < 0 or score > 100:
            conn.close()
            return "Error: Score must be between 0 and 100."

        if weightage < 0 or weightage > 100:
            conn.close()
            return "Error: Weightage must be between 0 and 100."

        cursor.execute("""
        UPDATE academic_records
        SET subject_name=?, record_type=?, score=?,
            grade=?, semester=?, weightage=?
        WHERE id=?
        """, (subject, record_type, score, grade, semester, weightage, id))

        conn.commit()
        conn.close()

        return redirect(url_for("show_records"))

    cursor.execute("SELECT * FROM academic_records WHERE id=?", (id,))
    record = cursor.fetchone()

    conn.close()

    return render_template("edit_record.html", record=record)

@app.route("/delete/<int:id>", methods=["POST"])
def delete_record(id):
    conn = sqlite3.connect("quietzone.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM academic_records WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("show_records"))

if __name__ == "__main__":
    app.run(debug=True, port=5001)
