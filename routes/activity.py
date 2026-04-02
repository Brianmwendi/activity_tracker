from flask import Blueprint, render_template, request, redirect, session, current_app

activity_bp = Blueprint('activity', __name__)

@activity_bp.route("/add-activity", methods=["GET", "POST"])
def add_activity():
    if session.get("role") != "dsr":
        return redirect("/")

    if request.method == "POST":
        activity_type = request.form["activity_type"]
        account_number = request.form["account_number"]
        name_abbr = request.form["name_abbr"]
        activity_date = request.form["activity_date"]

        cursor = current_app.config['CURSOR']
        db = current_app.config['DB']

        cursor.execute(
            """INSERT INTO activities 
            (user_id, activity_type, account_number, name_abbreviation, activity_date)
            VALUES (%s, %s, %s, %s, %s)""",
            (session["user_id"], activity_type, account_number, name_abbr, activity_date)
        )
        db.commit()

        return redirect("/dsr/dashboard")

    return render_template("add_activity.html")
@activity_bp.route("/admin/approve/<int:id>")
def approve_activity(id):
    if session.get("role") != "admin":
        return redirect("/")

    cursor = current_app.config['CURSOR']
    db = current_app.config['DB']

    cursor.execute("UPDATE activities SET status='approved' WHERE activity_id=%s", (id,))
    db.commit()

    return redirect("/admin/dashboard")


@activity_bp.route("/admin/reject/<int:id>")
def reject_activity(id):
    if session.get("role") != "admin":
        return redirect("/")

    cursor = current_app.config['CURSOR']
    db = current_app.config['DB']

    cursor.execute("UPDATE activities SET status='rejected' WHERE activity_id=%s", (id,))
    db.commit()

    return redirect("/admin/dashboard")