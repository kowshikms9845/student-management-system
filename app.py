from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"

# ---------- DATABASE ----------
def get_db():
    conn = sqlite3.connect("students.db")
    conn.row_factory = sqlite3.Row
    return conn

def create_table():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            roll TEXT,
            classroom TEXT,
            section TEXT,
            branch TEXT,
            address TEXT,
            phone TEXT,
            talent TEXT
        )
    """)
    conn.commit()
    conn.close()

create_table()

# ---------- LOGIN ----------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        username = request.form.get("username")
        password = request.form.get("password")

        if email == "admin@gmail.com" and username == "kowshik" and password == "kowshikms":
            session["user"] = username
            return redirect("/view")
        else:
            return render_template("login.html", error="Invalid login details")

    return render_template("login.html")

# ---------- LOGOUT ----------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# ---------- ADD STUDENT ----------
@app.route("/add", methods=["GET", "POST"])
def add():
    if "user" not in session:
        return redirect("/")

    if request.method == "POST":
        conn = get_db()
        conn.execute("""
            INSERT INTO students
            (name, roll, classroom, section, branch, address, phone, talent)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            request.form["name"],
            request.form["roll"],
            request.form["classroom"],
            request.form["section"],
            request.form["branch"],
            request.form["address"],
            request.form["phone"],
            request.form["talent"]
        ))
        conn.commit()
        conn.close()
        return redirect("/view")

    return render_template("add.html")

# ---------- VIEW STUDENTS ----------
@app.route("/view")
def view():
    if "user" not in session:
        return redirect("/")

    conn = get_db()
    students = conn.execute("SELECT * FROM students").fetchall()
    conn.close()
    return render_template("view.html", students=students)

# ---------- EDIT STUDENT ----------
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    if "user" not in session:
        return redirect("/")

    conn = get_db()

    if request.method == "POST":
        conn.execute("""
            UPDATE students SET
            name=?, roll=?, classroom=?, section=?, branch=?,
            address=?, phone=?, talent=?
            WHERE id=?
        """, (
            request.form["name"],
            request.form["roll"],
            request.form["classroom"],
            request.form["section"],
            request.form["branch"],
            request.form["address"],
            request.form["phone"],
            request.form["talent"],
            id
        ))
        conn.commit()
        conn.close()
        return redirect("/view")

    student = conn.execute("SELECT * FROM students WHERE id=?", (id,)).fetchone()
    conn.close()
    return render_template("edit.html", student=student)

# ---------- DELETE ----------
@app.route("/delete/<int:id>")
def delete(id):
    if "user" not in session:
        return redirect("/")

    conn = get_db()
    conn.execute("DELETE FROM students WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect("/view")

# ---------- RUN ----------
if __name__ == "__main__":
    app.run(debug=True)
