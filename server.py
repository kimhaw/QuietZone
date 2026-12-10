from flask import Flask, render_template, request, redirect
import wellbeing_check

web = Flask(__name__)
wellbeing_check.create_table()


@web.route("/")
@web.route("/checkin", methods=["GET", "POST"])
def checkin():
    if request.method == "POST":
        sleep_hours = float(request.form["sleep_hours"])
        stress = int(request.form["stress"])
        mood = int(request.form["mood"])

        wellbeing_check.save_checkin(sleep_hours, stress, mood)
        return redirect("/checkin")

    history = wellbeing_check.get_history()
    return render_template("checkin.html", history=history)


if __name__ == "__main__":
    web.run(debug=True)