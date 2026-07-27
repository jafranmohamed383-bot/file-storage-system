import os
import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, send_from_directory

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)
    import sqlite3

def init_db():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS files(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        filename TEXT,
        upload_date TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()

USERNAME = "admin"
PASSWORD = "admin123"

@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == USERNAME and password == PASSWORD:
            return redirect(url_for("dashboard"))
        else:
            return render_template("login.html", error="Invalid Username or Password")

    return render_template("login.html")


@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")
@app.route("/upload", methods=["GET", "POST"])
def upload():

    if request.method == "POST":

        file = request.files["file"]

        if file.filename != "":

            file.save(os.path.join(app.config["UPLOAD_FOLDER"], file.filename))

            conn = sqlite3.connect("database.db")
            cursor = conn.cursor()

            cursor.execute(
                "INSERT INTO files(filename, upload_date) VALUES (?, ?)",
                (file.filename, datetime.now().strftime("%d-%m-%Y %H:%M"))
            )

            conn.commit()
            conn.close()

            return redirect("/files")

    return render_template("upload.html")


@app.route("/files")
def files():

    search = request.args.get("search", "")

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    if search:
        cursor.execute(
            "SELECT * FROM files WHERE filename LIKE ?",
            ('%' + search + '%',)
        )
    else:
        cursor.execute("SELECT * FROM files")

    data = cursor.fetchall()
    conn.close()

    return render_template("files.html", files=data)

@app.route("/download/<filename>")
def download(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename, as_attachment=True)
@app.route("/delete/<int:id>")
def delete(id):

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("SELECT filename FROM files WHERE id=?", (id,))
    file = cursor.fetchone()

    if file:
        path = os.path.join(app.config["UPLOAD_FOLDER"], file[0])
        if os.path.exists(path):
            os.remove(path)

        cursor.execute("DELETE FROM files WHERE id=?", (id,))
        conn.commit()

    conn.close()

    return redirect("/files")
if __name__ == "__main__":
    app.run(debug=True)