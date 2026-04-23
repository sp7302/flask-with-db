# Implements a registration form, storing registrants in a SQLite database, 
# with support for deregistration

import sqlite3
from pathlib import Path
from flask import Flask, redirect, render_template, request

app = Flask(__name__)

# --- Paths ---
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "touch_the_earth.db"

# --- Activities ---
ACTIVITIES = [
    "Middle Ocoee Whitewater Rafting - April 18",
    "Paradise Garden & Little River Canyon - April 25",
    "River Tubing - Helen, GA - April 26",
    "Intro to Whitewater Kayaking - April 25-26"
]

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.set_trace_callback(print)
    return conn

# --- Initialize DB ---
conn = sqlite3.connect(DB_PATH)
conn.execute("""
    CREATE TABLE IF NOT EXISTS registrations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        activity TEXT NOT NULL
    )
""")
conn.commit()
conn.close()

# --- Routes ---
@app.route("/")
def index():
    return render_template("index.html", activities=ACTIVITIES)


@app.route("/register", methods=["POST"])
def register():

    # Validate name
    name = request.form.get("name", "").strip()
    if not name:
        return render_template("error.html", message="Missing name")

    # Validate activity
    activity = request.form.get("activity", "").strip()
    if not activity:
        return render_template("error.html", message="Missing activity")
    if activity not in ACTIVITIES:
        return render_template("error.html", message="Invalid activity")

    # Insert into DB
    conn = get_db_connection()
    conn.execute(
        "INSERT INTO registrations (name, activity) VALUES (?, ?)",
        (name, activity)
    )
    conn.commit()
    conn.close()

    return redirect("/registrants")


@app.route("/deregister", methods=["POST"])
def deregister():

    id = request.form.get("id")

    if id:
        conn = get_db_connection()
        conn.execute("DELETE FROM registrations WHERE id = ?", (id,))
        conn.commit()
        conn.close()

    return redirect("/registrants")


@app.route("/registrants")
def registrants():
    conn = get_db_connection()
    registrations = conn.execute("SELECT * FROM registrations").fetchall()
    conn.close()
    return render_template("registrants.html", registrations=registrations)


if __name__ == "__main__":
    app.run(debug=True)