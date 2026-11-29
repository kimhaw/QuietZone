from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# Study spaces around MMU Cyberjaya with id and checked_in_count for check-in/out tracking
STUDY_SPACES = [
    {
        "id": 1,
        "name": "MMU Library",
        "location": "Siti Hasmah Digital Library",
        "facilities": "Power sockets, Air-cond, Wi-Fi",
        "hours": "8:00 AM - 10:00 PM",
        "checked_in_count": 0,
    },
    {
        "id": 2,
        "name": "MMU Learning Point",
        "location": "Siti Hasmah Digital Library",
        "facilities": "Power sockets, Air-cond, Wi-Fi",
        "hours": "24/7",
        "checked_in_count": 0,
    },
    {
        "id": 3,
        "name": "Zus Coffee MMU Cyberjaya",
        "location": "STAD / Student Centre, MMU Cyberjaya",
        "facilities": "Coffee counter & pickup; specific details on power sockets, air-conditioning, and Wi-Fi",
        "hours": "7:00 AM - 9:40 PM (Mon-Sun)",
        "checked_in_count": 0,
    },
    {
        "id": 4,
        "name": "FCI Student Lounge",
        "location": "Faculty of Computing & Informatics, MMU Cyberjaya",
        "facilities": "Power sockets, air-conditioning, Wi-Fi; wheelchair-accessible entrance and parking noted for the faculty",
        "hours": "24/7",
        "checked_in_count": 0,
    },
    {
        "id": 5,
        "name": "FOM Student Lounge",
        "location": "Faculty of Management, MMU Cyberjaya",
        "facilities": "Power sockets, air-conditioning, Wi-Fi",
        "hours": "24/7",
        "checked_in_count": 0,
    },
    {
        "id": 6,
        "name": "FCM Student Lounge (Space Bar)",
        "location": "Faculty of Creative Multimedia, MMU Cyberjaya",
        "facilities": "Power sockets, air-conditioning, Wi-Fi",
        "hours": "24/7",
        "checked_in_count": 0,
    },
]

def find_space(space_id):
    # Find and return the study space dictionary matching space_id
    for space in STUDY_SPACES:
        if space["id"] == space_id:
            return space
    return None


@app.route("/")
def directory():
    query = request.args.get("q", "").strip()

    if query:
        filtered = [
            s for s in STUDY_SPACES
            if query.lower() in s["name"].lower() or query.lower() in s["location"].lower()
        ]
    else:
        filtered = STUDY_SPACES

    total_active = sum(s["checked_in_count"] for s in STUDY_SPACES)

    return render_template(
        "study_spaces.html",
        spaces=filtered,
        query=query,
        active_count=total_active,
    )


@app.route("/check-in/<int:space_id>", methods=["POST"])
def check_in(space_id):
    space = find_space(space_id)
    if space:
        space["checked_in_count"] += 1
    return redirect(url_for("directory"))


@app.route("/check-out/<int:space_id>", methods=["POST"])
def check_out(space_id):
    space = find_space(space_id)
    if space and space["checked_in_count"] > 0:
        space["checked_in_count"] -= 1
    return redirect(url_for("directory"))


if __name__ == "__main__":
    app.run(debug=True)