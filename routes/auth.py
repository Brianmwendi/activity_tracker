from flask import Blueprint, render_template, request, redirect, session, current_app
import bcrypt
from email_utils import send_email
import secrets

auth_bp = Blueprint('auth', __name__)
cursor = lambda: current_app.config['CURSOR']
db = lambda: current_app.config['DB']

# -------------------------
# Helpers
# -------------------------
def get_user_by_email(email):
    cursor().execute("SELECT * FROM users WHERE email=%s", (email,))
    return cursor().fetchone()

# -------------------------
# LOGIN
# -------------------------
@auth_bp.route("/", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"].encode('utf-8')
        user = get_user_by_email(email)

        if user and user["is_active"] and bcrypt.checkpw(password, user["password"].encode('utf-8')):
            # Store session info
            session["user_id"] = user["user_id"]
            session["user"] = user["name"]
            session["role"] = user["role"]
            session["email"] = user["email"]

            # Redirect based on password status
            if user.get("must_change_password"):
                return redirect("/change-password")

            # Redirect based on role
            if user["role"] == "admin":
                return redirect("/admin/dashboard")
            elif user["role"] == "dsr":
                return redirect("/dsr/dashboard")
        else:
            error = "Invalid credentials or account inactive"

    return render_template("login.html", error=error)


# -------------------------
# Admin creates DSR
# -------------------------
@auth_bp.route("/admin/create-dsr", methods=["GET", "POST"])
def create_dsr():
    if session.get("role") != "admin":
        return redirect("/")

    error = None
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]

        if get_user_by_email(email):
            error = "Email already exists"
        else:
            temp_password = secrets.token_urlsafe(8)
            hashed = bcrypt.hashpw(temp_password.encode('utf-8'), bcrypt.gensalt())

            cursor().execute(
                """INSERT INTO users 
                (name, email, role, password, must_change_password, is_active) 
                VALUES (%s, %s, %s, %s, %s, %s)""",
                (name, email, "dsr", hashed.decode('utf-8'), True, True)
            )
            db().commit()

            send_email(
                to_email=email,
                subject="Your Account",
                content=f"""Hello {name},

Your account has been created.

Temporary password: {temp_password}

Please log in and change your password immediately.
"""
            )

            error = f"DSR created. Password sent to {email}"
    return render_template("create_dsr.html", error=error)

# -------------------------
# Reset Password (Admin)
# -------------------------
@auth_bp.route("/admin/reset-password/<int:user_id>")
def reset_password(user_id):
    if session.get("role") != "admin":
        return redirect("/")

    cursor().execute("SELECT email, name FROM users WHERE user_id=%s", (user_id,))
    user = cursor().fetchone()

    if user:
        temp_password = secrets.token_urlsafe(8)
        hashed = bcrypt.hashpw(temp_password.encode('utf-8'), bcrypt.gensalt())

        cursor().execute(
            "UPDATE users SET password=%s, must_change_password=%s WHERE user_id=%s",
            (hashed.decode('utf-8'), True, user_id)
        )
        db().commit()

        send_email(
            to_email=user["email"],
            subject="Password Reset",
            content=f"""Hello {user['name']},

Your password has been reset.

Temporary password: {temp_password}

Please log in and change it immediately.
"""
        )

    return redirect("/dashboard")

# -------------------------
# Activate / Deactivate User
# -------------------------
@auth_bp.route("/admin/toggle-user/<int:user_id>")
def toggle_user(user_id):
    if session.get("role") != "admin":
        return redirect("/")

    cursor().execute("SELECT is_active, email FROM users WHERE user_id=%s", (user_id,))
    user = cursor().fetchone()

    # Prevent admin from deactivating themselves
    if user and user["email"] != session.get("email"):
        new_status = not user["is_active"]

        cursor().execute(
            "UPDATE users SET is_active=%s WHERE user_id=%s",
            (new_status, user_id)
        )
        db().commit()

    return redirect("/dashboard")

# -------------------------
# Change Password
# -------------------------
@auth_bp.route("/change-password", methods=["GET", "POST"])
def change_password():
    if "email" not in session:
        return redirect("/")

    email = session["email"]
    error = None

    if request.method == "POST":
        new_password = request.form["password"].encode('utf-8')
        hashed = bcrypt.hashpw(new_password, bcrypt.gensalt())

        cursor().execute(
            "UPDATE users SET password=%s, must_change_password=%s WHERE email=%s",
            (hashed.decode('utf-8'), False, email)
        )
        db().commit()

        return redirect("/dashboard")

    return render_template("set_password.html", error=error)

# -------------------------
# Logout
# -------------------------
@auth_bp.route("/logout")
def logout():
    session.clear()
    return redirect("/")