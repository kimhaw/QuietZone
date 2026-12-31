import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session, flash

app = Flask(__name__)
app.secret_key = "quietzone-dev-secret-key"

# Simple in-memory users for foundation-level demo/testing
USERS = {
    "student@mmu.edu.my": {
        "name": "Demo Student",
        "student_id": "student@mmu.edu.my",
        "password": "password123",
    }
}

# Smaller capacities for easy testing during demo
STUDY_SPACES = [
    {
        "id": 1,
        "name": "MMU Library",
        "location": "Siti Hasmah Digital Library",
        "facilities": "Power sockets, Air-cond, Wi-Fi",
        "hours": "8:00 AM - 10:00 PM",
        "capacity": 10,
        "checked_in_count": 0,
    },
    {
        "id": 2,
        "name": "MMU Learning Point",
        "location": "Siti Hasmah Digital Library",
        "facilities": "Power sockets, Air-cond, Wi-Fi",
        "hours": "24/7",
        "capacity": 6,
        "checked_in_count": 0,
    },
    {
        "id": 3,
        "name": "Zus Coffee MMU Cyberjaya",
        "location": "STAD / Student Centre, MMU Cyberjaya",
        "facilities": "Coffee counter & pickup; Wi-Fi",
        "hours": "7:00 AM - 9:40 PM (Mon-Sun)",
        "capacity": 4,
        "checked_in_count": 0,
    },
    {
        "id": 4,
        "name": "FCI Student Lounge",
        "location": "Faculty of Computing & Informatics, MMU Cyberjaya",
        "facilities": "Power sockets, Air-cond, Wi-Fi",
        "hours": "24/7",
        "capacity": 3,
        "checked_in_count": 0,
    },
    {
        "id": 5,
        "name": "FOM Student Lounge",
        "location": "Faculty of Management, MMU Cyberjaya",
        "facilities": "Power sockets, Air-cond, Wi-Fi",
        "hours": "24/7",
        "capacity": 2,
        "checked_in_count": 0,
    },
    {
        "id": 6,
        "name": "FCM Student Lounge (Space Bar)",
        "location": "Faculty of Creative Multimedia, MMU Cyberjaya",
        "facilities": "Power sockets, Air-cond, Wi-Fi",
        "hours": "24/7",
        "capacity": 2,
        "checked_in_count": 0,
    },
]


def find_space(space_id):
    for space in STUDY_SPACES:
        if space["id"] == space_id:
            return space
    return None


def get_free_seats(space):
    free = space["capacity"] - space["checked_in_count"]
    return free if free > 0 else 0


def get_crowd_level(checked_in, capacity):
    if capacity <= 0:
        return "Low"
    if checked_in >= capacity:
        return "Full"

    ratio = checked_in / capacity
    if ratio < 0.5:
        return "Low"
    if ratio < 0.8:
        return "Medium"
    return "High"


@app.route("/")
def home():
    return render_template("index.html", mode="login")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("index.html", mode="login")

    identifier = request.form.get("identifier", "").strip()
    password = request.form.get("password", "")

    if not identifier or not password:
        flash("Please enter your email/username and password.", "error")
        return render_template("index.html", mode="login", login_identifier=identifier)

    key = identifier.lower()
    user = USERS.get(key)
    if user and user["password"] == password:
        session["user_name"] = user["name"]
        session["user_id"] = user["student_id"]
        flash(f"Welcome back, {user['name']}.", "success")
        return redirect(url_for("directory"))

    flash("Invalid email/student ID or password.", "error")
    return render_template("index.html", mode="login", login_identifier=identifier)


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return render_template("index.html", mode="register")

    data = {
        "name": request.form.get("name", "").strip(),
        "student_id": request.form.get("student_id", "").strip(),
    }
    password = request.form.get("password", "")
    confirm_password = request.form.get("confirm_password", "")
    errors = {}

    if not data["name"]:
        errors["name"] = "Please enter your name."
    if not data["student_id"]:
        errors["student_id"] = "Please enter your email or student ID."
    elif data["student_id"].lower() in USERS:
        errors["student_id"] = "An account with this email or student ID already exists."
    if len(password) < 6:
        errors["password"] = "Password must be at least 6 characters."
    if password != confirm_password:
        errors["confirm_password"] = "Passwords do not match."

    if errors:
        return render_template(
            "index.html",
            mode="register",
            register_errors=errors,
            register_data=data,
        )

    USERS[data["student_id"].lower()] = {
        "name": data["name"],
        "student_id": data["student_id"],
        "password": password,
    }
    session["user_name"] = data["name"]
    session["user_id"] = data["student_id"]
    flash(f"Account created for {data['name']}.", "success")
    return redirect(url_for("directory"))


@app.route("/logout", methods=["POST"])
def logout():
    session.pop("user_name", None)
    session.pop("user_id", None)
    flash("You have logged out.", "info")
    return redirect(url_for("home"))


@app.route("/study-spaces")
def directory():
    query = request.args.get("q", "").strip()
    query_lower = query.lower()

    current_space_id = session.get("current_space_id")
    current_space = find_space(current_space_id) if current_space_id is not None else None

    if current_space and current_space["checked_in_count"] <= 0:
        session.pop("current_space_id", None)
        current_space_id = None
        current_space = None

    spaces_to_show = []
    for space in STUDY_SPACES:
        text = (
            space["name"] + " " + space["location"] + " " + space["facilities"] + " " + space["hours"]
        ).lower()
        if query == "" or query_lower in text:
            free_seats = get_free_seats(space)
            crowd = get_crowd_level(space["checked_in_count"], space["capacity"])

            can_check_in = (current_space_id is None) and (free_seats > 0)
            can_check_out = current_space_id == space["id"]

            item = dict(space)
            item["free_seats"] = free_seats
            item["crowd_level"] = crowd
            item["can_check_in"] = can_check_in
            item["can_check_out"] = can_check_out
            spaces_to_show.append(item)

    total_active = sum(s["checked_in_count"] for s in STUDY_SPACES)
    total_capacity = sum(s["capacity"] for s in STUDY_SPACES)
    total_free = sum(get_free_seats(s) for s in STUDY_SPACES)

    return render_template(
        "study_spaces.html",
        spaces=spaces_to_show,
        query=query,
        active_count=total_active,
        total_capacity=total_capacity,
        total_free_seats=total_free,
        current_space_id=current_space_id,
        current_space=current_space,
        user_name=session.get("user_name"),
    )


@app.route("/check-in/<int:space_id>", methods=["POST"])
def check_in(space_id):
    space = find_space(space_id)
    if not space:
        flash("Study space not found.", "error")
        return redirect(url_for("directory"))

    current_space_id = session.get("current_space_id")

    if current_space_id == space_id:
        flash(f"You are already checked in at {space['name']}.", "info")
        return redirect(url_for("directory"))

    if current_space_id is not None:
        active_space = find_space(current_space_id)
        active_name = active_space["name"] if active_space else "another space"
        flash(f"Check out from {active_name} first.", "error")
        return redirect(url_for("directory"))

    if get_free_seats(space) <= 0:
        flash(f"{space['name']} is full.", "error")
        return redirect(url_for("directory"))

    space["checked_in_count"] += 1
    session["current_space_id"] = space_id
    flash(f"Checked in to {space['name']}.", "success")
    return redirect(url_for("directory"))


@app.route("/check-out/<int:space_id>", methods=["POST"])
def check_out(space_id):
    space = find_space(space_id)
    if not space:
        flash("Study space not found.", "error")
        return redirect(url_for("directory"))

    current_space_id = session.get("current_space_id")
    if current_space_id != space_id:
        flash("You are not checked in here.", "error")
        return redirect(url_for("directory"))

    if space["checked_in_count"] > 0:
        space["checked_in_count"] -= 1

    session.pop("current_space_id", None)
    flash(f"Checked out from {space['name']}.", "success")
    return redirect(url_for("directory"))


# Academic Analytics routes
@app.route("/academic")
def academic_home():
    return render_template("academic_form.html")


@app.route("/academic_records")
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

    cursor.execute(
        """
    INSERT INTO academic_records
    (subject_name, record_type, score, grade, semester, weightage)
    VALUES (?, ?, ?, ?, ?, ?)
    """,
        (subject, record_type, score, grade, semester, weightage),
    )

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

        cursor.execute(
            """
        UPDATE academic_records
        SET subject_name=?, record_type=?, score=?,
            grade=?, semester=?, weightage=?
        WHERE id=?
        """,
            (subject, record_type, score, grade, semester, weightage, id),
        )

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

    cursor.execute("DELETE FROM academic_records WHERE id=?", (id,))

    conn.commit()
    conn.close()

    return redirect(url_for("show_records"))


@app.route("/wellbeing")
def show_wellbeing():
    conn = sqlite3.connect("quietzone_wellbeing.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT time_logged, sleep_hours, stress, mood, score
        FROM checkins
        ORDER BY id DESC
    """
    )

    records = cursor.fetchall()
    conn.close()

    return render_template("wellbeing_records.html", records=records)


@app.route("/calculator")
def calculator():
    return render_template("calculator.html")


@app.route("/calculate", methods=["POST"])
def calculate():
    quiz_score_text = request.form.get("quiz_score", "").strip()
    quiz_weightage_text = request.form.get("quiz_weightage", "").strip()

    test_score_text = request.form.get("test_score", "").strip()
    test_weightage_text = request.form.get("test_weightage", "").strip()

    assignment_score_text = request.form.get("assignment_score", "").strip()
    assignment_weightage_text = request.form.get("assignment_weightage", "").strip()

    if quiz_score_text == "" and quiz_weightage_text == "":
        quiz_score = 0
        quiz_weightage = 0
    elif quiz_score_text == "" or quiz_weightage_text == "":
        return "Please enter both Quiz score and weightage."
    else:
        quiz_score = float(quiz_score_text)
        quiz_weightage = float(quiz_weightage_text)

    if test_score_text == "" and test_weightage_text == "":
        test_score = 0
        test_weightage = 0
    elif test_score_text == "" or test_weightage_text == "":
        return "Please enter both Test score and weightage."
    else:
        test_score = float(test_score_text)
        test_weightage = float(test_weightage_text)

    if assignment_score_text == "" and assignment_weightage_text == "":
        assignment_score = 0
        assignment_weightage = 0
    elif assignment_score_text == "" or assignment_weightage_text == "":
        return "Please enter both Assignment score and weightage."
    else:
        assignment_score = float(assignment_score_text)
        assignment_weightage = float(assignment_weightage_text)

    final_weightage = float(request.form["final_weightage"])
    target_grade = request.form.get("target_grade")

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
        "D": 40,
    }

    if target_grade not in grade_marks:
        return "Please select a valid Target Grade."

    target_marks = grade_marks[target_grade]

    if quiz_score < 0 or quiz_score > quiz_weightage:
        return "Error: Quiz score cannot exceed its weightage."

    if test_score < 0 or test_score > test_weightage:
        return "Error: Test score cannot exceed its weightage."

    if assignment_score < 0 or assignment_score > assignment_weightage:
        return "Error: Assignment score cannot exceed its weightage."

    weightages = [quiz_weightage, test_weightage, assignment_weightage, final_weightage]

    for weightage in weightages:
        if weightage < 0 or weightage > 100:
            return "Error: Weightages must be between 0 and 100."

    if final_weightage <= 0:
        return "Error: Final Exam weightage must be greater than 0."

    total_weightage = sum(weightages)

    if abs(total_weightage - 100) > 0.01:
        return "Error: Total weightage must equal 100%."

    current_score = quiz_score + test_score + assignment_score
    required_score = target_marks - current_score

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
        final_weightage=final_weightage,
    )


if __name__ == "__main__":
    app.run(debug=True, port=5001)

