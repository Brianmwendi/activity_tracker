from flask import Blueprint, render_template, session, redirect, current_app

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route("/admin/dashboard")
def admin_dashboard():
    if session.get("role") != "admin":
        return redirect("/")

    cursor = current_app.config['CURSOR']

    # ================= COUNTS =================
    cursor.execute("SELECT COUNT(*) AS total_users FROM users")
    total_users = cursor.fetchone()["total_users"]

    cursor.execute("SELECT COUNT(*) AS total_activities FROM activities")
    total_activities = cursor.fetchone()["total_activities"]

    cursor.execute("SELECT COUNT(*) AS pending FROM activities WHERE status='pending'")
    pending = cursor.fetchone()["pending"]

    cursor.execute("SELECT COUNT(*) AS approved FROM activities WHERE status='approved'")
    approved = cursor.fetchone()["approved"]

    cursor.execute("SELECT COUNT(*) AS rejected FROM activities WHERE status='rejected'")
    rejected = cursor.fetchone()["rejected"]

    # ================= APPROVED BREAKDOWN =================
    cursor.execute("""
        SELECT activity_type, COUNT(*) AS total
        FROM activities
        WHERE status='approved'
        GROUP BY activity_type
    """)
    breakdown_data = cursor.fetchall()

    # Convert to dictionary
    breakdown = {
        "account_opening": 0,
        "paybill_opened": 0,
        "account_reactivation": 0
    }

    for row in breakdown_data:
        breakdown[row["activity_type"]] = row["total"]

    # ================= RECENT DATA =================
    cursor.execute("""
        SELECT user_id, name, email, role, is_active, created_at 
        FROM users
        ORDER BY created_at DESC
        LIMIT 2
    """)
    users = cursor.fetchall()

    cursor.execute("""
        SELECT a.activity_id, u.name AS dsr_name, a.activity_type,
               a.account_number, a.name_abbreviation,
               a.activity_date, a.status
        FROM activities a
        JOIN users u ON a.user_id = u.user_id
        ORDER BY a.activity_date DESC
        LIMIT 2
    """)
    activities = cursor.fetchall()

    return render_template(
        "dashboard_admin.html",
        user=session["user"],
        users=users,
        activities=activities,
        total_users=total_users,
        total_activities=total_activities,
        pending=pending,
        approved=approved,
        rejected=rejected,
        breakdown=breakdown
    )
# -------------------------
# ADMIN - All Users Page
# -------------------------
@dashboard_bp.route("/admin/users")
def admin_users():
    if session.get("role") != "admin":
        return redirect("/")

    cursor = current_app.config['CURSOR']

    cursor.execute("""
        SELECT user_id, name, email, role, is_active, created_at
        FROM users
        ORDER BY created_at DESC
    """)
    users = cursor.fetchall()

    return render_template(
        "admin_users.html",
        user=session["user"],
        users=users
    )

# -------------------------
# ADMIN - All Activities Page
# -------------------------
@dashboard_bp.route("/admin/activities")
def admin_activities():
    if session.get("role") != "admin":
        return redirect("/")

    cursor = current_app.config['CURSOR']

    cursor.execute("""
        SELECT a.activity_id, u.name AS dsr_name, a.activity_type,
               a.account_number, a.name_abbreviation,
               a.activity_date, a.status
        FROM activities a
        JOIN users u ON a.user_id = u.user_id
        ORDER BY a.activity_date DESC
    """)
    activities = cursor.fetchall()

    return render_template(
        "admin_activities.html",
        user=session["user"],
        activities=activities
    )

# -------------------------
# DSR DASHBOARD
# -------------------------
@dashboard_bp.route("/dsr/dashboard")
def dsr_dashboard():
    if session.get("role") != "dsr":
        return redirect("/")

    cursor = current_app.config['CURSOR']

    # ================= FULL DATA (FOR CARDS) =================
    cursor.execute("""
        SELECT activity_type, status
        FROM activities
        WHERE user_id = %s
    """, (session["user_id"],))
    
    all_activities = cursor.fetchall()

    # ================= COUNTS =================
    total_activities = len(all_activities)

    approved = len([a for a in all_activities if a["status"] == "approved"])
    pending = len([a for a in all_activities if a["status"] == "pending"])
    rejected = len([a for a in all_activities if a["status"] == "rejected"])

    # ================= BREAKDOWN =================
    account_opened = len([
        a for a in all_activities
        if a["activity_type"] == "account_opening" and a["status"] == "approved"
    ])

    paybill_opened = len([
        a for a in all_activities
        if a["activity_type"] == "paybill_opened" and a["status"] == "approved"
    ])

    reactivations = len([
        a for a in all_activities
        if a["activity_type"] == "account_reactivation" and a["status"] == "approved"
    ])

    # ================= RECENT DATA (FOR TABLE ONLY) =================
    cursor.execute("""
        SELECT activity_id, activity_type, account_number,
               name_abbreviation, activity_date, status
        FROM activities
        WHERE user_id = %s
        ORDER BY activity_date DESC
        LIMIT 2
    """, (session["user_id"],))
    
    activities = cursor.fetchall()

    return render_template(
        "dashboard_dsr.html",
        user=session["user"],
        activities=activities,
        total_activities=total_activities,
        approved=approved,
        pending=pending,
        rejected=rejected,
        account_opened=account_opened,
        paybill_opened=paybill_opened,
        reactivations=reactivations
    )

# -------------------------
# DSR - All Activities Page
# -------------------------
@dashboard_bp.route("/dsr/activities")
def dsr_activities():
    if session.get("role") != "dsr":
        return redirect("/")

    cursor = current_app.config['CURSOR']

    cursor.execute("""
        SELECT activity_id, activity_type, account_number,
               name_abbreviation, activity_date, status
        FROM activities
        WHERE user_id = %s
        ORDER BY activity_date DESC
    """, (session["user_id"],))
    
    activities = cursor.fetchall()

    return render_template(
        "dsr_activities.html",
        user=session["user"],
        activities=activities
    )