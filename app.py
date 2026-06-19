from functools import wraps

from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    send_file,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

from config import Config
from models.predictor import BusinessPerformancePredictor
from utils import db
from utils.admin_insights import (
    build_capacity_alerts,
    build_capacity_signals,
    build_low_performers,
    enrich_admin_prediction,
    enrich_staff_users,
)
from utils.reports import generate_excel_report, generate_pdf_report
from utils.user_insights import (
    build_track_alerts,
    enrich_prediction,
    score_trend,
    validate_service_unit,
)
from utils.validators import validate_name, validate_username

app = Flask(__name__)
app.config.from_object(Config)
predictor = BusinessPerformancePredictor()


def login_required(role=None):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if "user_id" not in session:
                flash("Please log in to continue.", "warning")
                return redirect(url_for("login"))
            if role and session.get("role") != role:
                flash("You do not have permission to access that page.", "danger")
                if session.get("role") == "admin":
                    return redirect(url_for("admin_dashboard"))
                return redirect(url_for("user_dashboard"))
            return view(*args, **kwargs)

        return wrapped

    return decorator


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("user_id"):
        return redirect(
            url_for("admin_dashboard")
            if session.get("role") == "admin"
            else url_for("user_dashboard")
        )

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = db.fetch_one(
            "SELECT id, username, password_hash, role FROM users WHERE username = %s",
            (username,),
        )

        if user and check_password_hash(user["password_hash"], password):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["role"] = user["role"]
            flash(f"Welcome back, {user['username']}!", "success")
            if user["role"] == "admin":
                return redirect(url_for("admin_dashboard"))
            return redirect(url_for("user_dashboard"))

        flash("Invalid username or password.", "danger")

    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if session.get("user_id"):
        return redirect(url_for("user_dashboard"))

    if request.method == "POST":
        name_raw = request.form.get("name", "")
        username_raw = request.form.get("username", "")
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")

        name, name_error = validate_name(name_raw)
        username, username_error = validate_username(username_raw)

        if name_error:
            flash(name_error, "danger")
        elif username_error:
            flash(username_error, "danger")
        elif not email or not password:
            flash("All fields are required.", "danger")
        elif password != confirm:
            flash("Passwords do not match.", "danger")
        elif len(password) < 6:
            flash("Password must be at least 6 characters.", "danger")
        elif db.fetch_one("SELECT id FROM users WHERE username = %s", (username,)):
            flash("Username already exists.", "danger")
        elif db.fetch_one("SELECT id FROM users WHERE email = %s", (email,)):
            flash("Email already registered.", "danger")
        else:
            db.execute(
                "INSERT INTO users (name, username, email, password_hash, role) VALUES (%s, %s, %s, %s, %s)",
                (name, username, email, generate_password_hash(password), "user"),
            )
            flash("Registration successful. Please log in.", "success")
            return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))


@app.route("/admin")
@login_required(role="admin")
def admin_dashboard():
    stats = db.fetch_one(
        """
        SELECT
            (SELECT COUNT(*) FROM users WHERE role = 'user') AS total_users,
            (SELECT COUNT(*) FROM business_metrics) AS total_metrics,
            (SELECT COUNT(*) FROM predictions) AS total_predictions,
            (SELECT COALESCE(AVG(performance_score), 0) FROM predictions) AS avg_performance,
            (SELECT COUNT(*) FROM users u WHERE u.role = 'user'
                AND NOT EXISTS (SELECT 1 FROM business_metrics bm WHERE bm.user_id = u.id)
            ) AS inactive_users,
            (SELECT COUNT(*) FROM users u WHERE u.role = 'user'
                AND EXISTS (SELECT 1 FROM business_metrics bm WHERE bm.user_id = u.id)
            ) AS active_users
        """
    )
    raw_users = db.fetch_all(
        """
        SELECT u.id, u.name, u.username, u.email, u.created_at,
               COUNT(DISTINCT bm.id) AS metrics_count,
               COUNT(DISTINCT p.id) AS predictions_count,
               COALESCE(AVG(p.performance_score), 0) AS avg_score
        FROM users u
        LEFT JOIN business_metrics bm ON bm.user_id = u.id
        LEFT JOIN predictions p ON p.user_id = u.id
        WHERE u.role = 'user'
        GROUP BY u.id, u.name, u.username, u.email, u.created_at
        ORDER BY u.created_at DESC
        """
    )
    users = enrich_staff_users(raw_users)
    low_performers = build_low_performers(users)

    raw_recent_predictions = db.fetch_all(
        """
        SELECT p.*, u.name, u.username, bm.service_unit, bm.month, bm.year, bm.revenue
        FROM predictions p
        JOIN users u ON u.id = p.user_id
        JOIN business_metrics bm ON bm.id = p.metric_id
        ORDER BY p.created_at DESC
        LIMIT 15
        """
    )
    recent_predictions = [enrich_admin_prediction(p) for p in raw_recent_predictions]

    all_submissions = db.fetch_all(
        """
        SELECT bm.month, bm.year, bm.service_unit, bm.revenue, bm.expenses,
               bm.employees, bm.customer_count, bm.created_at,
               u.name, u.username
        FROM business_metrics bm
        JOIN users u ON u.id = bm.user_id
        ORDER BY bm.created_at DESC
        LIMIT 15
        """
    )

    service_units = db.fetch_all(
        """
        SELECT bm.service_unit,
               COUNT(DISTINCT bm.id) AS submissions,
               COUNT(DISTINCT p.id) AS predictions,
               COALESCE(AVG(p.performance_score), 0) AS avg_score
        FROM business_metrics bm
        LEFT JOIN predictions p ON p.metric_id = bm.id
        GROUP BY bm.service_unit
        ORDER BY submissions DESC
        """
    )

    capacity_alerts = build_capacity_alerts(
        stats, service_units, low_performers, recent_predictions
    )
    capacity_signals = build_capacity_signals(recent_predictions)

    return render_template(
        "admin_dashboard.html",
        stats=stats,
        users=users,
        recent_predictions=recent_predictions,
        all_submissions=all_submissions,
        service_units=service_units,
        low_performers=low_performers,
        capacity_alerts=capacity_alerts,
        capacity_signals=capacity_signals,
        db_name=app.config["DB_NAME"],
    )


@app.route("/admin/download-report/excel")
@login_required(role="admin")
def download_report_excel():
    buffer = generate_excel_report()
    return send_file(
        buffer,
        as_attachment=True,
        download_name="bizpredict_report.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


@app.route("/admin/download-report/pdf")
@login_required(role="admin")
def download_report_pdf():
    buffer = generate_pdf_report()
    return send_file(
        buffer,
        as_attachment=True,
        download_name="bizpredict_report.pdf",
        mimetype="application/pdf",
    )


@app.route("/admin/delete-user/<int:user_id>", methods=["POST"])
@login_required(role="admin")
def delete_user(user_id):
    user = db.fetch_one("SELECT id, role FROM users WHERE id = %s", (user_id,))
    if not user or user["role"] == "admin":
        flash("Cannot delete this user.", "danger")
    else:
        db.execute("DELETE FROM predictions WHERE user_id = %s", (user_id,))
        db.execute("DELETE FROM business_metrics WHERE user_id = %s", (user_id,))
        db.execute("DELETE FROM users WHERE id = %s", (user_id,))
        flash("User deleted successfully.", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/dashboard")
@login_required(role="user")
def user_dashboard():
    metrics = db.fetch_all(
        """
        SELECT * FROM business_metrics
        WHERE user_id = %s
        ORDER BY created_at DESC
        LIMIT 10
        """,
        (session["user_id"],),
    )
    raw_predictions = db.fetch_all(
        """
        SELECT p.*, bm.revenue, bm.expenses, bm.month, bm.year, bm.service_unit,
               bm.employees, bm.marketing_spend, bm.customer_count
        FROM predictions p
        JOIN business_metrics bm ON bm.id = p.metric_id
        WHERE p.user_id = %s
        ORDER BY p.created_at DESC
        LIMIT 10
        """,
        (session["user_id"],),
    )
    predictions = [enrich_prediction(dict(p)) for p in raw_predictions]
    latest = predictions[0] if predictions else None
    trend_delta, trend_direction = score_trend(predictions)
    track_alerts = build_track_alerts(predictions)

    return render_template(
        "user_dashboard.html",
        metrics=metrics,
        predictions=predictions,
        latest=latest,
        trend_delta=trend_delta,
        trend_direction=trend_direction,
        track_alerts=track_alerts,
    )


@app.route("/predict", methods=["POST"])
@login_required(role="user")
def predict():
    try:
        revenue = float(request.form.get("revenue", 0))
        expenses = float(request.form.get("expenses", 0))
        employees = int(request.form.get("employees", 0))
        marketing_spend = float(request.form.get("marketing_spend", 0))
        customer_count = int(request.form.get("customer_count", 0))
        month = request.form.get("month", "")
        year = int(request.form.get("year", 0))
        service_unit, unit_error = validate_service_unit(
            request.form.get("service_unit", "")
        )

        if unit_error:
            flash(unit_error, "danger")
            return redirect(url_for("user_dashboard"))

        if any(v <= 0 for v in [revenue, expenses, employees, marketing_spend, customer_count, year]):
            flash("All values must be greater than zero.", "danger")
            return redirect(url_for("user_dashboard"))

        metric_id = db.execute(
            """
            INSERT INTO business_metrics
            (user_id, revenue, expenses, employees, marketing_spend, customer_count, service_unit, month, year)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                session["user_id"],
                revenue,
                expenses,
                employees,
                marketing_spend,
                customer_count,
                service_unit,
                month,
                year,
            ),
        )

        result = predictor.predict(
            revenue, expenses, employees, marketing_spend, customer_count
        )

        db.execute(
            """
            INSERT INTO predictions
            (user_id, metric_id, predicted_revenue, predicted_profit, performance_score, confidence_score, growth_rate)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (
                session["user_id"],
                metric_id,
                result["predicted_revenue"],
                result["predicted_profit"],
                result["performance_score"],
                result["confidence_score"],
                result["growth_rate"],
            ),
        )

        flash(
            f"Prediction complete for {service_unit} ({month} {year})! "
            f"Score: {result['performance_score']}/100 — Confidence: {result['confidence_score']}%",
            "success",
        )
    except (ValueError, TypeError):
        flash("Please enter valid numeric values.", "danger")

    return redirect(url_for("user_dashboard"))


if __name__ == "__main__":
    app.run(debug=True, port=5000)
