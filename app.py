from flask import Flask, render_template, request, redirect, url_for, session, flash

app = Flask(__name__)
# Required for Flask session and flash messages
app.secret_key = "quietzone-dev-secret-key"

# Study spaces around MMU Cyberjaya with seat capacity and check-in tracking
STUDY_SPACES = [
    {
        "id": 1,
        "name": "MMU Library",
        "location": "Siti Hasmah Digital Library",
        "facilities": "Power sockets, Air-cond, Wi-Fi",
        "hours": "8:00 AM - 10:00 PM",
        "capacity": 300,
        "checked_in_count": 0,
    },
    {
        "id": 2,
        "name": "MMU Learning Point",
        "location": "Siti Hasmah Digital Library",
        "facilities": "Power sockets, Air-cond, Wi-Fi",
        "hours": "24/7",
        "capacity": 150,
        "checked_in_count": 0,
    },
    {
        "id": 3,
        "name": "Zus Coffee MMU Cyberjaya",
        "location": "STAD / Student Centre, MMU Cyberjaya",
        "facilities": "Coffee counter & pickup; specific details on power sockets, air-conditioning, and Wi-Fi",
        "hours": "7:00 AM - 9:40 PM (Mon-Sun)",
        "capacity": 40,
        "checked_in_count": 0,
    },
    {
        "id": 4,
        "name": "FCI Student Lounge",
        "location": "Faculty of Computing & Informatics, MMU Cyberjaya",
        "facilities": "Power sockets, air-conditioning, Wi-Fi; wheelchair-accessible entrance and parking noted for the faculty",
        "hours": "24/7",
        "capacity": 30,
        "checked_in_count": 0,
    },
    {
        "id": 5,
        "name": "FOM Student Lounge",
        "location": "Faculty of Management, MMU Cyberjaya",
        "facilities": "Power sockets, air-conditioning, Wi-Fi",
        "hours": "24/7",
        "capacity": 20,
        "checked_in_count": 0,
    },
    {
        "id": 6,
        "name": "FCM Student Lounge (Space Bar)",
        "location": "Faculty of Creative Multimedia, MMU Cyberjaya",
        "facilities": "Power sockets, air-conditioning, Wi-Fi",
        "hours": "24/7",
        "capacity": 20,
        "checked_in_count": 0,
    },
]


def find_space(space_id):
    for space in STUDY_SPACES:
        if space["id"] == space_id:
            return space
    return None


def get_free_seats(space):
    return max(0, space["capacity"] - space["checked_in_count"])


def get_crowd_level(checked_in_count, capacity):
    # Estimate crowd status relative to how many seats the space has
    if capacity <= 0:
        return "Quiet"
    occupancy_ratio = checked_in_count / capacity
    if occupancy_ratio < 0.5:
        return "Quiet"
    elif occupancy_ratio < 0.8:
        return "Moderate"
    return "Busy"


@app.route("/")
def directory():
    query = request.args.get("q", "").strip()
    current_space_id = session.get("current_space_id")
    current_space = find_space(current_space_id) if current_space_id is not None else None

    # Clean up stale session state if count somehow reached 0
    if current_space and current_space["checked_in_count"] <= 0:
        session.pop("current_space_id", None)
        current_space_id = None
        current_space = None

    if query:
        q_lower = query.lower()
        filtered = [
            s for s in STUDY_SPACES
            if (
                q_lower in s["name"].lower()
                or q_lower in s["location"].lower()
                or q_lower in s["facilities"].lower()
                or q_lower in s["hours"].lower()
            )
        ]
    else:
        filtered = STUDY_SPACES

    spaces_enriched = [
        {
            **s,
            "free_seats": get_free_seats(s),
            "crowd_level": get_crowd_level(s["checked_in_count"], s["capacity"]),
        }
        for s in filtered
    ]

    total_active = sum(s["checked_in_count"] for s in STUDY_SPACES)
    total_capacity = sum(s["capacity"] for s in STUDY_SPACES)
    total_free_seats = sum(get_free_seats(s) for s in STUDY_SPACES)

    return render_template(
        "study_spaces.html",
        spaces=spaces_enriched,
        query=query,
        active_count=total_active,
        total_capacity=total_capacity,
        total_free_seats=total_free_seats,
        current_space_id=current_space_id,
        current_space=current_space,
    )


@app.route("/check-in/<int:space_id>", methods=["POST"])
def check_in(space_id):
    space = find_space(space_id)
    if not space:
        flash("Study space not found.", "error")
        return redirect(url_for("directory"))

    current_space_id = session.get("current_space_id")

    # Already checked into this exact space
    if current_space_id == space_id:
        flash(f"You are already checked in at {space['name']}.", "info")
        return redirect(url_for("directory"))

    # Already checked into another space -> block check-in until checked out
    if current_space_id is not None:
        active_space = find_space(current_space_id)
        active_name = active_space["name"] if active_space else "another study space"
        flash(
            f"You are currently checked in at {active_name}. Please check out first before checking into {space['name']}.",
            "error",
        )
        return redirect(url_for("directory"))

    # Block check-in if the space has no free seats left
    if get_free_seats(space) <= 0:
        flash(f"{space['name']} is currently full (0 free seats).", "error")
        return redirect(url_for("directory"))

    # Otherwise, check into this space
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

    # Only allow checking out from the space the student is currently checked into
    if current_space_id != space_id:
        if current_space_id is not None:
            active_space = find_space(current_space_id)
            active_name = active_space["name"] if active_space else "another space"
            flash(f"You are not checked in here—your active check-in is at {active_name}.", "error")
        else:
            flash(f"You are not checked in to {space['name']}.", "error")
        return redirect(url_for("directory"))

    if space["checked_in_count"] > 0:
        space["checked_in_count"] -= 1

    session.pop("current_space_id", None)
    flash(f"Checked out from {space['name']}. You can now check in to another space.", "success")
    return redirect(url_for("directory"))


if __name__ == "__main__":
    app.run(debug=True)