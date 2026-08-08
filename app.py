from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from pathlib import Path

app = Flask(__name__)
DATABASE = Path(__file__).with_name("jobs.db")


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company TEXT NOT NULL,
            position TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Applied',
            date_applied TEXT,
            notes TEXT
        )
    """)
    conn.commit()
    conn.close()


@app.route("/")
def index():
    conn = get_db_connection()
    jobs = conn.execute("SELECT * FROM jobs ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("index.html", jobs=jobs)


@app.route("/add", methods=["POST"])
def add_job():
    company = request.form["company"].strip()
    position = request.form["position"].strip()
    status = request.form["status"]
    date_applied = request.form.get("date_applied", "")
    notes = request.form.get("notes", "").strip()

    if company and position:
        conn = get_db_connection()
        conn.execute(
            """
            INSERT INTO jobs (company, position, status, date_applied, notes)
            VALUES (?, ?, ?, ?, ?)
            """,
            (company, position, status, date_applied, notes),
        )
        conn.commit()
        conn.close()

    return redirect(url_for("index"))


@app.route("/update/<int:job_id>", methods=["POST"])
def update_job(job_id):
    status = request.form["status"]

    conn = get_db_connection()
    conn.execute(
        "UPDATE jobs SET status = ? WHERE id = ?",
        (status, job_id),
    )
    conn.commit()
    conn.close()

    return redirect(url_for("index"))


@app.route("/delete/<int:job_id>", methods=["POST"])
def delete_job(job_id):
    conn = get_db_connection()
    conn.execute("DELETE FROM jobs WHERE id = ?", (job_id,))
    conn.commit()
    conn.close()

    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
