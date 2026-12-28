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


# Calculate required Final Exam score based on Target Grade
@app.route("/calculate", methods=["POST"])
def calculate():

    # Get optional Quiz information
    quiz_score_text = request.form.get("quiz_score", "").strip()
    quiz_weightage_text = request.form.get("quiz_weightage", "").strip()

    # Get optional Test information
    test_score_text = request.form.get("test_score", "").strip()
    test_weightage_text = request.form.get("test_weightage", "").strip()

    # Get optional Assignment information
    assignment_score_text = request.form.get("assignment_score", "").strip()
    assignment_weightage_text = request.form.get("assignment_weightage", "").strip()

    # Check Quiz information
    if quiz_score_text == "" and quiz_weightage_text == "":
        quiz_score = 0
        quiz_weightage = 0
    elif quiz_score_text == "" or quiz_weightage_text == "":
        return "Please enter both Quiz score and weightage."
    else:
        quiz_score = float(quiz_score_text)
        quiz_weightage = float(quiz_weightage_text)

    # Check Test information
    if test_score_text == "" and test_weightage_text == "":
        test_score = 0
        test_weightage = 0
    elif test_score_text == "" or test_weightage_text == "":
        return "Please enter both Test score and weightage."
    else:
        test_score = float(test_score_text)
        test_weightage = float(test_weightage_text)

    # Check Assignment information
    if assignment_score_text == "" and assignment_weightage_text == "":
        assignment_score = 0
        assignment_weightage = 0
    elif assignment_score_text == "" or assignment_weightage_text == "":
        return "Please enter both Assignment score and weightage."
    else:
        assignment_score = float(assignment_score_text)
        assignment_weightage = float(assignment_weightage_text)

    # Get Final Exam weightage and Target Grade
    final_weightage = float(request.form["final_weightage"])
    target_grade = request.form.get("target_grade")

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

    # Check scores
    if quiz_score < 0 or quiz_score > quiz_weightage:
        return "Error: Quiz score cannot exceed its weightage."

    if test_score < 0 or test_score > test_weightage:
        return "Error: Test score cannot exceed its weightage."

    if assignment_score < 0 or assignment_score > assignment_weightage:
        return "Error: Assignment score cannot exceed its weightage."

    # Check weightages
    weightages = [
        quiz_weightage,
        test_weightage,
        assignment_weightage,
        final_weightage
    ]

    for weightage in weightages:
        if weightage < 0 or weightage > 100:
            return "Error: Weightages must be between 0 and 100."

    if final_weightage <= 0:
        return "Error: Final Exam weightage must be greater than 0."

    # Check total weightage
    total_weightage = sum(weightages)

    if abs(total_weightage - 100) > 0.01:
        return "Error: Total weightage must equal 100%."

    # Calculate current score
    current_score = (
        quiz_score +
        test_score +
        assignment_score
    )

    # Calculate required Final Exam score
    required_score = target_marks - current_score

    # Check if Target Grade is achievable
    if required_score > final_weightage:
        return "Your Target Grade is not achievable."

    if required_score < 0:
        required_score = 0

    return render_template(
    "calculator_result.html",
    quiz_score=quiz_score,
    quiz_weightage=quiz_weightage,
    test_score=test_score,
    test_weightage=test_weightage,
    assignment_score=assignment_score,
    assignment_weightage=assignment_weightage,
    required_score=round(required_score, 2),
    target_grade=target_grade,
    target_marks=target_marks,
    final_weightage=final_weightage
)


if __name__ == "__main__":
    app.run(debug=True, port=5001)

