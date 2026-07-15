import sqlite3
from flask import Flask, render_template, request, send_file, redirect, session
import joblib
import numpy as np
import csv
import os
from datetime import datetime
import matplotlib.pyplot as plt
from reportlab.pdfgen import canvas
from openpyxl import Workbook
import smtplib
from email.message import EmailMessage

app = Flask(__name__)

# ==========================
# Secret Key
# ==========================

app.secret_key = "student_prediction_secret_key"

# ==========================
# Load Machine Learning Model
# ==========================

model = joblib.load("model/student_model.pkl")

# ==========================
# SQLite Connection
# ==========================

def get_connection():

    conn = sqlite3.connect("student.db")
    conn.row_factory = sqlite3.Row

    return conn


# ==========================
# Create Database
# ==========================

conn = get_connection()
cursor = conn.cursor()

# --------------------------
# Prediction Table
# --------------------------

cursor.execute("""

CREATE TABLE IF NOT EXISTS predictions(

id INTEGER PRIMARY KEY AUTOINCREMENT,

hours REAL,

attendance REAL,

previous_score REAL,

prediction REAL,

prediction_date TEXT

)

""")

# --------------------------
# Users Table
# --------------------------

cursor.execute("""

CREATE TABLE IF NOT EXISTS users(

id INTEGER PRIMARY KEY AUTOINCREMENT,

name TEXT NOT NULL,

email TEXT UNIQUE NOT NULL,

username TEXT UNIQUE NOT NULL,

password TEXT NOT NULL,

created_at TEXT

)

""")

conn.commit()

# --------------------------
# Old Database Support
# --------------------------

try:

    cursor.execute(
        "ALTER TABLE predictions ADD COLUMN prediction_date TEXT"
    )

    conn.commit()

except sqlite3.OperationalError:
    pass

conn.close()


# ==========================
# Variables
# ==========================

csv_file = "prediction_history.csv"

excel_file = "prediction_history.xlsx"

MODEL_NAME = "Random Forest"

R2_SCORE = 0.80

MAE = 2.78


# ==========================
# Email Configuration
# ==========================

EMAIL_ADDRESS = "YOUR_GMAIL@gmail.com"

EMAIL_PASSWORD = "YOUR_APP_PASSWORD"


# ==========================
# Create CSV
# ==========================

if not os.path.exists(csv_file):

    with open(csv_file, "w", newline="") as file:

        writer = csv.writer(file)

        writer.writerow([
            "Hours",
            "Attendance",
            "Previous Score",
            "Prediction",
            "Date"
        ])


# ==========================
# Home Page
# ==========================

@app.route("/")
def home():

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""

    SELECT *

    FROM predictions

    ORDER BY id DESC

    """)

    rows = cursor.fetchall()

    conn.close()

    history = []

    for row in rows:

        history.append({

            "id": row["id"],

            "hours": row["hours"],

            "attendance": row["attendance"],

            "previous_score": row["previous_score"],

            "prediction": row["prediction"],

            "prediction_date": row["prediction_date"]

        })

    return render_template(

        "index.html",

        history=history,

        model_name=MODEL_NAME,

        total_predictions=len(history),

        r2=R2_SCORE,

        mae=MAE

    )
# part2
# part2A
# ==========================
# Prediction Route
# ==========================

@app.route("/predict", methods=["POST"])
def predict():

    hours = float(request.form["hours"])
    attendance = float(request.form["attendance"])
    previous_score = float(request.form["previous_score"])

    prediction = model.predict(
        np.array([[hours, attendance, previous_score]])
    )

    predicted_score = round(float(prediction[0]), 2)

    prediction_date = datetime.now().strftime("%d-%m-%Y %I:%M %p")

    # ==========================
    # Grade & Result
    # ==========================

    if predicted_score >= 90:
        grade = "A+"
        result = "PASS"

    elif predicted_score >= 80:
        grade = "A"
        result = "PASS"

    elif predicted_score >= 70:
        grade = "B"
        result = "PASS"

    elif predicted_score >= 60:
        grade = "C"
        result = "PASS"

    elif predicted_score >= 50:
        grade = "D"
        result = "PASS"

    else:
        grade = "F"
        result = "FAIL"

    # ==========================
    # Save Prediction
    # ==========================

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""

        INSERT INTO predictions
        (
            hours,
            attendance,
            previous_score,
            prediction,
            prediction_date
        )

        VALUES (?, ?, ?, ?, ?)

    """, (

        hours,
        attendance,
        previous_score,
        predicted_score,
        prediction_date

    ))

    conn.commit()

    # ==========================
    # Read Prediction History
    # ==========================

    cursor.execute("""

        SELECT *

        FROM predictions

        ORDER BY id DESC

    """)

    rows = cursor.fetchall()

    history = []

    for row in rows:

        history.append({

            "id": row["id"],
            "hours": row["hours"],
            "attendance": row["attendance"],
            "previous_score": row["previous_score"],
            "prediction": row["prediction"],
            "prediction_date": row["prediction_date"]

        })

    conn.close()

    # ==========================
    # Save CSV
    # ==========================

    with open(csv_file, "a", newline="") as file:

        writer = csv.writer(file)

        writer.writerow([

            hours,
            attendance,
            previous_score,
            predicted_score,
            prediction_date

        ])

    # ==========================
    # Create Excel
    # ==========================

    workbook = Workbook()

    sheet = workbook.active

    sheet.title = "Prediction History"

    sheet.append([
        "ID",
        "Hours",
        "Attendance",
        "Previous Score",
        "Prediction",
        "Date"
    ])

    for row in history:

        sheet.append([

            row["id"],
            row["hours"],
            row["attendance"],
            row["previous_score"],
            row["prediction"],
            row["prediction_date"]

        ])

    workbook.save(excel_file)
    # part3a

        # ==========================
    # Send Email Report (Optional)
    # ==========================

    email = request.form.get("email")

    if email:

        try:

            message = EmailMessage()

            message["Subject"] = "Student Prediction Report"

            message["From"] = EMAIL_ADDRESS

            message["To"] = email

            message.set_content(f"""

Student Performance Prediction Report

Hours Studied : {hours}

Attendance : {attendance}

Previous Score : {previous_score}

Predicted Score : {predicted_score}

Grade : {grade}

Result : {result}

Prediction Date : {prediction_date}

Model : {MODEL_NAME}

R² Score : {R2_SCORE}

MAE : {MAE}

            """)

            with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:

                smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)

                smtp.send_message(message)

        except Exception as e:

            print("Email Error :", e)


    # ==========================
    # Leaderboard
    # ==========================

    leaderboard = sorted(

        history,

        key=lambda x: x["prediction"],

        reverse=True

    )[:10]


    # ==========================
    # Return Page
    # ==========================

    return render_template(

        "index.html",

        prediction_text=f"Predicted Final Score : {predicted_score}",

        predicted_score=predicted_score,

        hours=hours,

        attendance=attendance,

        previous_score=previous_score,

        grade=grade,

        result=result,

        prediction_date=prediction_date,

        history=history,

        leaderboard=leaderboard,

        model_name=MODEL_NAME,

        total_predictions=len(history),

        r2=R2_SCORE,

        mae=MAE

    )
# part2B
# ==========================
# Edit Prediction
# ==========================

@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_prediction(id):

    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    if request.method == "POST":

        hours = float(request.form["hours"])
        attendance = float(request.form["attendance"])
        previous_score = float(request.form["previous_score"])

        prediction = model.predict(
            np.array([[hours, attendance, previous_score]])
        )

        predicted_score = round(float(prediction[0]), 2)

        prediction_date = datetime.now().strftime("%d-%m-%Y %I:%M %p")

        # ==========================
        # Grade System
        # ==========================

        if predicted_score >= 90:

            grade = "A+"
            result = "PASS"

        elif predicted_score >= 80:

            grade = "A"
            result = "PASS"

        elif predicted_score >= 70:

            grade = "B"
            result = "PASS"

        elif predicted_score >= 60:

            grade = "C"
            result = "PASS"

        elif predicted_score >= 50:

            grade = "D"
            result = "PASS"

        else:

            grade = "F"
            result = "FAIL"

        # ==========================
        # Update Database
        # ==========================

        cursor.execute("""

            UPDATE predictions

            SET

                hours=?,

                attendance=?,

                previous_score=?,

                prediction=?,

                prediction_date=?

            WHERE id=?

        """, (

            hours,

            attendance,

            previous_score,

            predicted_score,

            prediction_date,

            id

        ))

        conn.commit()

        # ==========================
        # Recreate Excel File
        # ==========================

        cursor.execute("""

            SELECT *

            FROM predictions

            ORDER BY id DESC

        """)

        rows = cursor.fetchall()

        workbook = Workbook()

        sheet = workbook.active

        sheet.title = "Prediction History"

        sheet.append([
            "ID",
            "Hours",
            "Attendance",
            "Previous Score",
            "Prediction",
            "Date"
        ])

        for row in rows:

            sheet.append([

                row["id"],
                row["hours"],
                row["attendance"],
                row["previous_score"],
                row["prediction"],
                row["prediction_date"]

            ])

        workbook.save(excel_file)

        conn.close()

        return redirect("/")

    cursor.execute(

        "SELECT * FROM predictions WHERE id=?",

        (id,)

    )

    row = cursor.fetchone()

    conn.close()

    return render_template(

        "edit.html",

        row=row

    )
# part3
# # part3A
# ==========================
# Download Prediction PDF
# ==========================

@app.route("/download_pdf")
def download_pdf():

    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM predictions
        ORDER BY prediction DESC
    """)

    rows = cursor.fetchall()

    conn.close()

    pdf_file = "prediction_report.pdf"

    c = canvas.Canvas(pdf_file)

    c.setTitle("Prediction Report")

    c.setFont("Helvetica-Bold",18)
    c.drawString(130,810,"Student Performance Report")

    c.setFont("Helvetica",11)

    c.drawString(30,785,f"Model : {MODEL_NAME}")
    c.drawString(210,785,f"R² Score : {R2_SCORE}")
    c.drawString(380,785,f"MAE : {MAE}")

    y=755

    for row in rows:

        c.drawString(
            20,
            y,
            f"ID:{row['id']} | Hours:{row['hours']} | Attendance:{row['attendance']} | Previous:{row['previous_score']}"
        )

        y-=18

        c.drawString(
            40,
            y,
            f"Prediction:{row['prediction']} | Date:{row['prediction_date']}"
        )

        y-=22

        if y<40:

            c.showPage()

            c.setFont("Helvetica",11)

            y=800

    c.save()

    return send_file(
        pdf_file,
        as_attachment=True
    )


# ==========================
# Student Report Card PDF
# ==========================

@app.route("/student_report_pdf")
def student_report_pdf():

    if "user" not in session:
        return redirect("/login")

    conn=get_connection()

    cursor=conn.cursor()

    cursor.execute("""

        SELECT *

        FROM predictions

        ORDER BY id DESC

        LIMIT 1

    """)

    row=cursor.fetchone()

    conn.close()

    if row is None:

        return redirect("/")

    score=row["prediction"]

    if score>=90:
        grade="A+"
        result="PASS"

    elif score>=80:
        grade="A"
        result="PASS"

    elif score>=70:
        grade="B"
        result="PASS"

    elif score>=60:
        grade="C"
        result="PASS"

    elif score>=50:
        grade="D"
        result="PASS"

    else:
        grade="F"
        result="FAIL"

    pdf_file="student_report_card.pdf"

    c=canvas.Canvas(pdf_file)

    c.setTitle("Student Report Card")

    c.setFont("Helvetica-Bold",22)

    c.drawString(150,800,"Student Report Card")

    c.setFont("Helvetica",14)

    c.drawString(60,740,f"Hours Studied : {row['hours']}")

    c.drawString(60,710,f"Attendance : {row['attendance']} %")

    c.drawString(60,680,f"Previous Score : {row['previous_score']}")

    c.drawString(60,650,f"Predicted Score : {row['prediction']}")

    c.drawString(60,620,f"Grade : {grade}")

    c.drawString(60,590,f"Result : {result}")

    c.drawString(60,560,f"Prediction Date : {row['prediction_date']}")

    c.save()

    return send_file(
        pdf_file,
        as_attachment=True
    )

# part4a
# ==========================
# Download Excel
# ==========================

@app.route("/download_excel")
def download_excel():

    if "user" not in session:
        return redirect("/login")

    workbook = Workbook()

    sheet = workbook.active

    sheet.title = "Prediction History"

    sheet.append([
        "ID",
        "Hours",
        "Attendance",
        "Previous Score",
        "Prediction",
        "Date"
    ])

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM predictions
        ORDER BY prediction DESC
    """)

    rows = cursor.fetchall()

    conn.close()

    for row in rows:

        sheet.append([
            row["id"],
            row["hours"],
            row["attendance"],
            row["previous_score"],
            row["prediction"],
            row["prediction_date"]
        ])

    workbook.save(excel_file)

    return send_file(
        excel_file,
        as_attachment=True
    )


# ==========================
# Download CSV
# ==========================

@app.route("/download_csv")
def download_csv():

    if "user" not in session:
        return redirect("/login")

    return send_file(
        csv_file,
        as_attachment=True
    )


# ==========================
# Leaderboard
# ==========================

@app.route("/leaderboard")
def leaderboard():

    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM predictions
        ORDER BY prediction DESC
        LIMIT 10
    """)

    leaderboard = cursor.fetchall()

    conn.close()

    return render_template(
        "leaderboard.html",
        leaderboard=leaderboard
    )


# ==========================
# Send Email Report
# ==========================

@app.route("/send_email/<int:id>")
def send_email(id):

    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM predictions WHERE id=?",
        (id,)
    )

    row = cursor.fetchone()

    conn.close()

    if row is None:
        return redirect("/")

    try:

        message = EmailMessage()

        message["Subject"] = "Student Prediction Report"

        message["From"] = EMAIL_ADDRESS

        # अपनी Email यहाँ लिखें या User Registration से Email लें
        message["To"] = EMAIL_ADDRESS

        message.set_content(f"""
Student Performance Prediction Report

Hours Studied : {row['hours']}
Attendance : {row['attendance']} %

Previous Score : {row['previous_score']}

Predicted Score : {row['prediction']}

Prediction Date : {row['prediction_date']}

Model : {MODEL_NAME}

R² Score : {R2_SCORE}

MAE : {MAE}
""")

        with smtplib.SMTP_SSL("smtp.gmail.com",465) as smtp:

            smtp.login(
                EMAIL_ADDRESS,
                EMAIL_PASSWORD
            )

            smtp.send_message(message)

        return "<h3>Email Sent Successfully.</h3>"

    except Exception as e:

        return f"<h3>Email Error : {e}</h3>"


# part3B


# ==========================
# Search Prediction
# ==========================

@app.route("/search", methods=["POST"])
def search():

    keyword = request.form["keyword"].strip()

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""

        SELECT *

        FROM predictions

        WHERE

        CAST(id AS TEXT) LIKE ?

        OR CAST(hours AS TEXT) LIKE ?

        OR CAST(attendance AS TEXT) LIKE ?

        OR CAST(previous_score AS TEXT) LIKE ?

        OR CAST(prediction AS TEXT) LIKE ?

        OR prediction_date LIKE ?

        ORDER BY prediction DESC

    """, (

        f"%{keyword}%",

        f"%{keyword}%",

        f"%{keyword}%",

        f"%{keyword}%",

        f"%{keyword}%",

        f"%{keyword}%"

    ))

    rows = cursor.fetchall()

    conn.close()

    history = []

    for row in rows:

        history.append({

            "id": row["id"],
            "hours": row["hours"],
            "attendance": row["attendance"],
            "previous_score": row["previous_score"],
            "prediction": row["prediction"],
            "prediction_date": row["prediction_date"]

        })

    leaderboard = sorted(
        history,
        key=lambda x: x["prediction"],
        reverse=True
    )[:10]

    return render_template(

        "index.html",

        history=history,

        leaderboard=leaderboard,

        model_name=MODEL_NAME,

        total_predictions=len(history),

        r2=R2_SCORE,

        mae=MAE

    )


# ==========================
# Delete Prediction
# ==========================

@app.route("/delete/<int:id>")
def delete_prediction(id):

    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM predictions WHERE id=?",
        (id,)
    )

    conn.commit()

    conn.close()

    return redirect("/")


# ==========================
# Statistics
# ==========================

@app.route("/statistics")
def statistics():

    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM predictions")
    total = cursor.fetchone()[0]

    cursor.execute("SELECT AVG(prediction) FROM predictions")
    average = cursor.fetchone()[0]

    cursor.execute("SELECT MAX(prediction) FROM predictions")
    highest = cursor.fetchone()[0]

    cursor.execute("SELECT MIN(prediction) FROM predictions")
    lowest = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM predictions
        WHERE prediction >= 50
    """)
    pass_count = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM predictions
        WHERE prediction < 50
    """)
    fail_count = cursor.fetchone()[0]

    cursor.execute("""
        SELECT prediction_date
        FROM predictions
        ORDER BY id DESC
        LIMIT 1
    """)

    last_prediction = cursor.fetchone()

    conn.close()

    return render_template(

        "statistics.html",

        total=total,

        average=round(average,2) if average else 0,

        highest=highest if highest else 0,

        lowest=lowest if lowest else 0,

        pass_count=pass_count,

        fail_count=fail_count,

        last_prediction=last_prediction["prediction_date"] if last_prediction else "No Data",

        model_name=MODEL_NAME,

        r2=R2_SCORE,

        mae=MAE

    )
# part4
# ==========================
# USER REGISTRATION
# ==========================

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"].strip()
        email = request.form["email"].strip()
        username = request.form["username"].strip()
        password = request.form["password"].strip()

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE username=? OR email=?",
            (username, email)
        )

        user = cursor.fetchone()

        if user:

            conn.close()

            return render_template(
                "register.html",
                error="Username or Email already exists."
            )

        created_at = datetime.now().strftime("%d-%m-%Y %I:%M %p")

        cursor.execute("""

            INSERT INTO users
            (
                name,
                email,
                username,
                password,
                created_at
            )

            VALUES (?, ?, ?, ?, ?)

        """, (

            name,
            email,
            username,
            password,
            created_at

        ))

        conn.commit()

        conn.close()

        return redirect("/login")

    return render_template("register.html")


# ==========================
# LOGIN SYSTEM
# ==========================

@app.route("/login", methods=["GET", "POST"])
def login():

    if "user" in session:

        return redirect("/dashboard")

    if request.method == "POST":

        username = request.form["username"].strip()

        password = request.form["password"].strip()

        conn = get_connection()

        cursor = conn.cursor()

        cursor.execute("""

            SELECT *

            FROM users

            WHERE username=? AND password=?

        """, (

            username,
            password

        ))

        user = cursor.fetchone()

        conn.close()

        if user:

            session["user"] = user["username"]

            session["name"] = user["name"]

            session["email"] = user["email"]

            return redirect("/dashboard")

        return render_template(

            "login.html",

            error="Invalid Username or Password"

        )

    return render_template("login.html")


# ==========================
# LOGOUT
# ==========================

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/login")

# part5a

# ==========================
# DASHBOARD
# ==========================

@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM predictions")
    total_predictions = cursor.fetchone()[0]

    cursor.execute("SELECT AVG(prediction) FROM predictions")
    average_prediction = cursor.fetchone()[0]

    cursor.execute("SELECT MAX(prediction) FROM predictions")
    highest_prediction = cursor.fetchone()[0]

    cursor.execute("SELECT MIN(prediction) FROM predictions")
    lowest_prediction = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM predictions
        WHERE prediction>=50
    """)
    pass_count = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM predictions
        WHERE prediction<50
    """)
    fail_count = cursor.fetchone()[0]

    cursor.execute("""
        SELECT prediction_date
        FROM predictions
        ORDER BY id DESC
        LIMIT 1
    """)

    last_prediction = cursor.fetchone()

    cursor.execute("""
        SELECT *
        FROM predictions
        ORDER BY prediction DESC
        LIMIT 10
    """)

    leaderboard = cursor.fetchall()

    conn.close()

    return render_template(

        "dashboard.html",

        username=session["name"],

        email=session["email"],

        model_name=MODEL_NAME,

        total_predictions=total_predictions,

        average_prediction=round(
            average_prediction,2
        ) if average_prediction else 0,

        highest_prediction=highest_prediction if highest_prediction else 0,

        lowest_prediction=lowest_prediction if lowest_prediction else 0,

        pass_count=pass_count,

        fail_count=fail_count,

        leaderboard=leaderboard,

        last_prediction=last_prediction["prediction_date"] if last_prediction else "No Prediction",

        r2=R2_SCORE,

        mae=MAE

    )


# ==========================
# LEADERBOARD PAGE
# ==========================

@app.route("/leaderboard")
def leaderboard():

    if "user" not in session:
        return redirect("/login")

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""

        SELECT *

        FROM predictions

        ORDER BY prediction DESC

        LIMIT 10

    """)

    leaderboard = cursor.fetchall()

    conn.close()

    return render_template(

        "leaderboard.html",

        leaderboard=leaderboard

    )


# ==========================
# ABOUT
# ==========================

@app.route("/about")
def about():

    return render_template("about.html")


# ==========================
# CONTACT
# ==========================

@app.route("/contact")
def contact():

    return render_template("contact.html")


# ==========================
# ERROR 404
# ==========================

@app.errorhandler(404)
def page_not_found(error):

    return render_template("404.html"),404


# ==========================
# RUN FLASK
# ==========================

if __name__=="__main__":

    app.run(

        host="0.0.0.0",

        port=5000,

        debug=True

    )