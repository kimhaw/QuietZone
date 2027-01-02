from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)


# Home page
@app.route("/")
def home():
    return render_template("academic_form.html")


# View academic records
@app.route("/academic_records")
def show_records():
    conn = sqlite3.connect("quietzone.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM academic_records")
    records = cursor.fetchall()

    conn.close()

    return render_template("academic_records.html", records=records)


# Save new academic record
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


# Edit academic record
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


# Delete academic record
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


# View Wellbeing records
@app.route("/wellbeing")
def show_wellbeing():
    conn = sqlite3.connect("quietzone_wellbeing.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT time_logged, sleep_hours, stress, mood, score
        FROM checkins
        ORDER BY id DESC
    """)

    records = cursor.fetchall()
    conn.close()

    return render_template(
        "wellbeing_records.html",
        records=records
    )


# Show Calculator page
@app.route("/calculator")
def calculator():
    return render_template("calculator.html")


# Calculate required Final Assessment score
@app.route("/calculate", methods=["POST"])
def calculate():

    # Optional assessments
    assessment_types = [
        "quiz",
        "test",
        "assignment"
    ]

    current_score = 0
    total_weightage = 0
    assessment_records = []

    # Get optional assessment information
    for assessment in assessment_types:

        score_text = request.form.get(
            assessment + "_score", ""
        ).strip()

        weightage_text = request.form.get(
            assessment + "_weightage", ""
        ).strip()

        # Ignore empty assessments
        if score_text == "" and weightage_text == "":
            continue

        # Check if both fields are entered
        if score_text == "" or weightage_text == "":
            return "Please enter both score and weightage."

        try:
            score = float(score_text)
            weightage = float(weightage_text)
        except ValueError:
            return "Error: Please enter valid numbers."

        # Check score and weightage
        if score < 0 or weightage <= 0:
            return "Error: Score and weightage must be valid."

        if score > weightage:
            return "Error: Score cannot exceed its weightage."

        if weightage > 100:
            return "Error: Weightage cannot exceed 100%."

        current_score += score
        total_weightage += weightage

        # Save assessment information for result page
        assessment_records.append({
            "name": assessment.capitalize(),
            "score": score,
            "weightage": weightage
        })

    # Get Final Assessment information
    final_assessment_type = request.form.get(
        "final_assessment_type"
    )

    final_weightage_text = request.form.get(
        "final_weightage", ""
    ).strip()

    target_grade = request.form.get("target_grade")

    # Check Final Assessment
    if not final_assessment_type:
        return "Please select a Final Assessment."

    if final_weightage_text == "":
        return "Please enter Final Assessment weightage."

    try:
        final_weightage = float(final_weightage_text)
    except ValueError:
        return "Error: Please enter a valid Final Assessment weightage."

    if final_weightage <= 0 or final_weightage > 100:
        return "Error: Final Assessment weightage must be between 0 and 100."

    # Check Final Assessment selection
    valid_assessments = [
        "Final Exam",
        "Assignment",
        "Coursework",
        "Other Assessment"
    ]

    if final_assessment_type not in valid_assessments:
        return "Please select a valid Final Assessment."

    # MMU Grade minimum marks
    grade_marks = {
        "A+": 90,
        "A": 80,
        "A-": 75,
        "B+": 70,
        "B": 64,
        "B-": 60,
        "C+": 55,
        "C": 50,
        "C-": 47,
        "D+": 44,
        "D": 40
    }

    # Check Target Grade
    if target_grade not in grade_marks:
        return "Please select a valid Target Grade."

    target_marks = grade_marks[target_grade]

    # Check total weightage
    total_weightage += final_weightage

    if abs(total_weightage - 100) > 0.01:
        return "Error: Total weightage must equal 100%."

    # Calculate required Final Assessment score
    required_score = target_marks - current_score

    # Check if Target Grade is achievable
    if required_score > final_weightage:
        return "Your Target Grade is not achievable."

    if required_score < 0:
        required_score = 0

    # Display calculation result
    return render_template(
        "calculator_result.html",
        assessment_records=assessment_records,
        final_assessment_type=final_assessment_type,
        required_score=round(required_score, 2),
        final_weightage=final_weightage,
        target_grade=target_grade,
        target_marks=target_marks,
        current_score=round(current_score, 2)
    )

if __name__ == "__main__":
    app.run(debug=True, port=5001)
