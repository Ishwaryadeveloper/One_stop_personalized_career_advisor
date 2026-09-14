from flask import Flask, render_template, request, redirect, url_for, session, flash, g, jsonify
import sqlite3
import os
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from datetime import datetime
app = Flask(__name__)
app.secret_key = "career_advisor_secret_key_change_this_in_production"

DATABASE = os.path.join("database", "career_advisor.db")


# ---------------------------
# Database Helpers
# ---------------------------
def get_db():
    db = getattr(g, "_database", None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db


@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, "_database", None)
    if db is not None:
        db.close()


def init_db():
    os.makedirs("database", exist_ok=True)
    db = sqlite3.connect(DATABASE)
    cursor = db.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            age INTEGER,
            education_level TEXT,
            stream TEXT,
            interests TEXT,
            skills TEXT,
            location TEXT,
            phone TEXT,
            bio TEXT,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS career_test_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            analytical_score INTEGER,
            creative_score INTEGER,
            social_score INTEGER,
            technical_score INTEGER,
            leadership_score INTEGER,
            recommended_field TEXT,
            taken_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS colleges (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            location TEXT,
            courses_offered TEXT,
            ranking INTEGER,
            website TEXT,
            fees_range TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scholarships (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            provider TEXT,
            eligibility TEXT,
            amount TEXT,
            deadline TEXT,
            link TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            company TEXT,
            location TEXT,
            field TEXT,
            experience_required TEXT,
            salary_range TEXT,
            link TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS contact_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            subject TEXT,
            message TEXT,
            submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    db.commit()

    # Seed sample data only if tables are empty
    cursor.execute("SELECT COUNT(*) FROM colleges")
    if cursor.fetchone()[0] == 0:
        cursor.executemany(
            "INSERT INTO colleges (name, location, courses_offered, ranking, website, fees_range) VALUES (?, ?, ?, ?, ?, ?)",
            [
                ("IIT Madras", "Chennai, Tamil Nadu", "Engineering, Technology", 1, "https://www.iitm.ac.in", "₹2L - ₹8L"),
                ("Anna University", "Chennai, Tamil Nadu", "Engineering, Architecture", 15, "https://www.annauniv.edu", "₹50K - ₹2L"),
                ("Loyola College", "Chennai, Tamil Nadu", "Arts, Science, Commerce", 20, "https://www.loyolacollege.edu", "₹30K - ₹1L"),
                ("NIT Trichy", "Tiruchirappalli, Tamil Nadu", "Engineering, Technology", 9, "https://www.nitt.edu", "₹1.5L - ₹6L"),
            ]
        )

    cursor.execute("SELECT COUNT(*) FROM scholarships")
    if cursor.fetchone()[0] == 0:
        cursor.executemany(
            "INSERT INTO scholarships (name, provider, eligibility, amount, deadline, link) VALUES (?, ?, ?, ?, ?, ?)",
            [
                ("National Merit Scholarship", "Govt of India", "12th pass, family income < ₹2.5L", "₹12,000/year", "2026-08-15", "https://scholarships.gov.in"),
                ("AICTE Pragati Scholarship", "AICTE", "Girl students in technical courses", "₹50,000/year", "2026-09-30", "https://www.aicte-pragati-saksham-gov.in"),
                ("Tamil Nadu State Scholarship", "TN Govt", "TN domicile, merit based", "₹10,000 - ₹25,000", "2026-07-31", "https://tnscholarship.tn.gov.in"),
            ]
        )

    cursor.execute("SELECT COUNT(*) FROM jobs")
    if cursor.fetchone()[0] == 0:
        cursor.executemany(
            "INSERT INTO jobs (title, company, location, field, experience_required, salary_range, link) VALUES (?, ?, ?, ?, ?, ?, ?)",
            [
                ("Software Engineer Intern", "TCS", "Chennai", "Technology", "0-1 years", "₹15K - ₹25K/month", "#"),
                ("Data Analyst", "Zoho", "Chennai", "Analytics", "0-2 years", "₹4L - ₹7L/year", "#"),
                ("Graphic Designer", "Freelance Studio", "Remote", "Creative", "0-3 years", "₹3L - ₹6L/year", "#"),
            ]
        )

    db.commit()
    db.close()


# ---------------------------
# Auth Decorator
# ---------------------------
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function


# ---------------------------
# Public Routes
# ---------------------------
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        subject = request.form.get("subject")
        message = request.form.get("message")

        db = get_db()
        db.execute(
            "INSERT INTO contact_messages (name, email, subject, message) VALUES (?, ?, ?, ?)",
            (name, email, subject, message)
        )
        db.commit()
        flash("Your message has been sent successfully!", "success")
        return redirect(url_for("contact"))

    return render_template("contact.html")


# ---------------------------
# Auth Routes
# ---------------------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        full_name = request.form.get("full_name")
        email = request.form.get("email")
        password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")

        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return redirect(url_for("register"))

        db = get_db()
        existing = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if existing:
            flash("Email already registered. Please log in.", "danger")
            return redirect(url_for("login"))

        hashed_pw = generate_password_hash(password)
        db.execute(
            "INSERT INTO users (full_name, email, password) VALUES (?, ?, ?)",
            (full_name, email, hashed_pw)
        )
        db.commit()
        flash("Registration successful! Please log in.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        db = get_db()
        user = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["user_name"] = user["full_name"]
            flash(f"Welcome back, {user['full_name']}!", "success")
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid email or password.", "danger")
            return redirect(url_for("login"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))


# ---------------------------
# Protected Routes
# ---------------------------
@app.route("/dashboard")
@login_required
def dashboard():
    db = get_db()
    user = db.execute("SELECT * FROM users WHERE id = ?", (session["user_id"],)).fetchone()
    profile = db.execute("SELECT * FROM profiles WHERE user_id = ?", (session["user_id"],)).fetchone()
    latest_test = db.execute(
        "SELECT * FROM career_test_results WHERE user_id = ? ORDER BY taken_at DESC LIMIT 1",
        (session["user_id"],)
    ).fetchone()

    return render_template("dashboard.html", user=user, profile=profile, latest_test=latest_test)


@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    db = get_db()

    if request.method == "POST":
        age = request.form.get("age")
        education_level = request.form.get("education_level")
        stream = request.form.get("stream")
        interests = request.form.get("interests")
        skills = request.form.get("skills")
        location = request.form.get("location")
        phone = request.form.get("phone")
        bio = request.form.get("bio")

        existing = db.execute("SELECT * FROM profiles WHERE user_id = ?", (session["user_id"],)).fetchone()

        if existing:
            db.execute("""
                UPDATE profiles SET age=?, education_level=?, stream=?, interests=?,
                skills=?, location=?, phone=?, bio=? WHERE user_id=?
            """, (age, education_level, stream, interests, skills, location, phone, bio, session["user_id"]))
        else:
            db.execute("""
                INSERT INTO profiles (user_id, age, education_level, stream, interests, skills, location, phone, bio)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (session["user_id"], age, education_level, stream, interests, skills, location, phone, bio))

        db.commit()
        flash("Profile updated successfully!", "success")
        return redirect(url_for("profile"))

    profile_data = db.execute("SELECT * FROM profiles WHERE user_id = ?", (session["user_id"],)).fetchone()
    return render_template("profile.html", profile=profile_data)

@app.route("/profile/delete", methods=["POST"])
@login_required
def delete_profile():
    db = get_db()

    try:
        db.execute(
            "DELETE FROM profiles WHERE user_id = ?",
            (session["user_id"],)
        )
        db.commit()
        flash("Profile deleted successfully.", "success")

    except Exception:
        db.rollback()
        flash("Unable to delete profile.", "danger")

    return redirect(url_for("profile"))


@app.route("/api/profile", methods=["GET"])
@login_required
def api_get_profile():
    db = get_db()

    profile = db.execute(
        "SELECT * FROM profiles WHERE user_id = ?",
        (session["user_id"],)
    ).fetchone()

    if not profile:
        return jsonify({
            "success": False,
            "message": "Profile not found"
        }), 404

    return jsonify({
        "success": True,
        "profile": {
            "id": profile["id"],
            "user_id": profile["user_id"],
            "age": profile["age"],
            "education_level": profile["education_level"],
            "stream": profile["stream"],
            "interests": profile["interests"],
            "skills": profile["skills"],
            "location": profile["location"],
            "phone": profile["phone"],
            "bio": profile["bio"]
        }
    }), 200


@app.route("/api/profile", methods=["POST"])
@login_required
def api_create_profile():
    data = request.get_json()
    if not data.get("age"):
        return jsonify({
            "success": False,
            "message": "Age is required"
        }), 400

    if not data.get("education_level"):
        return jsonify({
            "success": False,
            "message": "Education level is required"
        }), 400

    if not data.get("stream"):
        return jsonify({
            "success": False,
            "message": "Stream is required"
        }), 400

    if not data.get("skills"):
        return jsonify({
            "success": False,
            "message": "Skills are required"
        }), 400

    db = get_db()

    existing = db.execute(
        "SELECT * FROM profiles WHERE user_id = ?",
        (session["user_id"],)
    ).fetchone()

    if existing:
        return jsonify({
            "success": False,
            "message": "Profile already exists. Use PUT to update it."
        }), 409

    db.execute("""
        INSERT INTO profiles
        (user_id, age, education_level, stream, interests, skills, location, phone, bio)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        session["user_id"],
        data.get("age"),
        data.get("education_level"),
        data.get("stream"),
        data.get("interests"),
        data.get("skills"),
        data.get("location"),
        data.get("phone"),
        data.get("bio")
    ))

    db.commit()

    return jsonify({
        "success": True,
        "message": "Profile created successfully"
    }), 201

@app.route("/api/profile", methods=["PUT"])
@login_required
def api_update_profile():
    data = request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "message": "JSON data is required"
        }), 400

    db = get_db()

    existing = db.execute(
        "SELECT * FROM profiles WHERE user_id = ?",
        (session["user_id"],)
    ).fetchone()

    if not existing:
        return jsonify({
            "success": False,
            "message": "Profile not found"
        }), 404

    db.execute("""
        UPDATE profiles
        SET age=?, education_level=?, stream=?, interests=?,
            skills=?, location=?, phone=?, bio=?
        WHERE user_id=?
    """, (
        data.get("age"),
        data.get("education_level"),
        data.get("stream"),
        data.get("interests"),
        data.get("skills"),
        data.get("location"),
        data.get("phone"),
        data.get("bio"),
        session["user_id"]
    ))

    db.commit()

    return jsonify({
        "success": True,
        "message": "Profile updated successfully"
    }), 200

@app.route("/api/profile", methods=["DELETE"])
@login_required
def api_delete_profile():
    db = get_db()

    existing = db.execute(
        "SELECT * FROM profiles WHERE user_id = ?",
        (session["user_id"],)
    ).fetchone()

    if not existing:
        return jsonify({
            "success": False,
            "message": "Profile not found"
        }), 404

    db.execute(
        "DELETE FROM profiles WHERE user_id = ?",
        (session["user_id"],)
    )
    db.commit()

    return jsonify({
        "success": True,
        "message": "Profile deleted successfully"
    }), 200

@app.route("/career_test", methods=["GET", "POST"])
@login_required
def career_test():
    if request.method == "POST":
        # Each question maps to a category; scores summed from form values (1-5 scale)
        analytical = sum(int(request.form.get(f"analytical_{i}", 0)) for i in range(1, 4))
        creative = sum(int(request.form.get(f"creative_{i}", 0)) for i in range(1, 4))
        social = sum(int(request.form.get(f"social_{i}", 0)) for i in range(1, 4))
        technical = sum(int(request.form.get(f"technical_{i}", 0)) for i in range(1, 4))
        leadership = sum(int(request.form.get(f"leadership_{i}", 0)) for i in range(1, 4))

        scores = {
            "Analytical & Research": analytical,
            "Creative & Design": creative,
            "Social & Communication": social,
            "Technical & Engineering": technical,
            "Leadership & Management": leadership
        }
        recommended_field = max(scores, key=scores.get)

        db = get_db()
        db.execute("""
            INSERT INTO career_test_results
            (user_id, analytical_score, creative_score, social_score, technical_score, leadership_score, recommended_field)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (session["user_id"], analytical, creative, social, technical, leadership, recommended_field))
        db.commit()

        flash("Career test completed! Check your recommendations.", "success")
        return redirect(url_for("recommendations"))

    return render_template("career_test.html")


@app.route("/recommendations")
@login_required
def recommendations():
    db = get_db()
    latest_test = db.execute(
        "SELECT * FROM career_test_results WHERE user_id = ? ORDER BY taken_at DESC LIMIT 1",
        (session["user_id"],)
    ).fetchone()

    career_paths = {
        "Analytical & Research": ["Data Scientist", "Research Analyst", "Actuary", "Economist"],
        "Creative & Design": ["Graphic Designer", "UI/UX Designer", "Content Creator", "Architect"],
        "Social & Communication": ["HR Manager", "Teacher", "Public Relations Officer", "Counselor"],
        "Technical & Engineering": ["Software Engineer", "Mechanical Engineer", "Civil Engineer", "Data Engineer"],
        "Leadership & Management": ["Business Analyst", "Product Manager", "Entrepreneur", "Operations Manager"]
    }

    suggested = []
    score_percentages = {}

    if latest_test:
        suggested = career_paths.get(latest_test["recommended_field"], [])
        score_percentages = {
            "analytical": round(latest_test["analytical_score"] / 15 * 100),
            "creative": round(latest_test["creative_score"] / 15 * 100),
            "social": round(latest_test["social_score"] / 15 * 100),
            "technical": round(latest_test["technical_score"] / 15 * 100),
            "leadership": round(latest_test["leadership_score"] / 15 * 100),
        }

    return render_template(
        "recommendations.html",
        latest_test=latest_test,
        suggested=suggested,
        score_percentages=score_percentages
    )

@app.route("/colleges")
@login_required
def colleges():
    db = get_db()
    search = request.args.get("search", "")
    if search:
        college_list = db.execute(
            "SELECT * FROM colleges WHERE name LIKE ? OR location LIKE ? OR courses_offered LIKE ?",
            (f"%{search}%", f"%{search}%", f"%{search}%")
        ).fetchall()
    else:
        college_list = db.execute("SELECT * FROM colleges ORDER BY ranking ASC").fetchall()

    return render_template("colleges.html", colleges=college_list, search=search)


@app.route("/scholarships")
@login_required
def scholarships():
    db = get_db()
    scholarship_list = db.execute("SELECT * FROM scholarships ORDER BY deadline ASC").fetchall()
    return render_template("scholarships.html", scholarships=scholarship_list)


@app.route("/jobs")
@login_required
def jobs():
    db = get_db()
    field_filter = request.args.get("field", "")
    if field_filter:
        job_list = db.execute("SELECT * FROM jobs WHERE field = ?", (field_filter,)).fetchall()
    else:
        job_list = db.execute("SELECT * FROM jobs").fetchall()

    all_fields = db.execute("SELECT DISTINCT field FROM jobs").fetchall()
    return render_template("jobs.html", jobs=job_list, fields=all_fields, selected_field=field_filter)


@app.route("/roadmap")
@login_required
def roadmap():
    db = get_db()
    latest_test = db.execute(
        "SELECT * FROM career_test_results WHERE user_id = ? ORDER BY taken_at DESC LIMIT 1",
        (session["user_id"],)
    ).fetchone()

    roadmaps = {
        "Analytical & Research": [
            "Complete 12th with Maths/Science", "Pursue B.Sc in Statistics/Economics or B.Tech",
            "Learn Python, R, SQL", "Intern in research/analytics roles", "Pursue M.Sc/MBA if needed"
        ],
        "Creative & Design": [
            "Build a design portfolio early", "Pursue B.Des or relevant diploma",
            "Learn Figma, Adobe Suite", "Freelance or intern with studios", "Specialize in UI/UX or branding"
        ],
        "Social & Communication": [
            "Develop strong communication skills", "Pursue BA Psychology/Mass Comm/HR",
            "Volunteer for leadership roles", "Intern in HR/PR/counseling", "Pursue certifications in your niche"
        ],
        "Technical & Engineering": [
            "Complete 12th with PCM", "Pursue B.E/B.Tech in relevant branch",
            "Build projects & learn coding", "Do internships in tech companies", "Consider M.Tech or certifications"
        ],
        "Leadership & Management": [
            "Build organizing/leadership experience", "Pursue BBA or B.Com",
            "Learn business tools & analytics", "Intern in operations/strategy roles", "Pursue an MBA"
        ]
    }

    steps = []
    if latest_test:
        steps = roadmaps.get(latest_test["recommended_field"], [])

    return render_template("roadmap.html", latest_test=latest_test, steps=steps)

# ---------------------------
# Error Handling
# ---------------------------
@app.errorhandler(404)
def page_not_found(error):
    return jsonify({
        "success": False,
        "message": "Page or API endpoint not found"
    }), 404


@app.errorhandler(500)
def internal_server_error(error):
    return jsonify({
        "success": False,
        "message": "Internal server error"
    }), 500
# ---------------------------
# Run App
# ---------------------------
if __name__ == "__main__":
    init_db()
    app.run(debug=True)