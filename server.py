from flask import Flask, render_template, request, redirect
import wellbeing_check

web = Flask(__name__)
wellbeing_check.create_table()


@web.route("/")
@web.route("/checkin", methods=["GET", "POST"])
def checkin():
    error = None

    if request.method == "POST":
        sleep_hours = float(request.form["sleep_hours"])
        stress = int(request.form["stress"])
        mood = int(request.form["mood"])

        if sleep_hours < 0 or sleep_hours > 24:
            error = "Sleep hours must be between 0 and 24."
        elif stress < 1 or stress > 5 or mood < 1 or mood > 5:
            error = "Stress and mood must be between 1 and 5."
        else:
            wellbeing_check.save_checkin(sleep_hours, stress, mood)
            return redirect("/checkin")

    history = wellbeing_check.get_history()
    weekly_bars = wellbeing_check.get_last_7_days()
    latest_score = history[-1][4] if history else 0
    return render_template(
        "checkin.html",
        history=history,
        weekly_bars=weekly_bars,
        latest_score=latest_score,
        error=error,
    )


@web.route("/delete/<int:checkin_id>", methods=["POST"])
def delete_checkin(checkin_id):
    wellbeing_check.delete_checkin(checkin_id)
    return redirect("/checkin")


if __name__ == "__main__":
    web.run(debug=True)