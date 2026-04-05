from flask import Flask, render_template, request, redirect, session, jsonify
import mysql.connector
import base64
import numpy as np
import cv2
import random

app = Flask(__name__)
app.secret_key = "secret123"

# DB Connection
connection = mysql.connector.connect(
    host="localhost",
    user="root",
    password="root123",
    database="voting_db"
)

cursor = connection.cursor()

otp_store = {}

# ---------------- HOME ----------------
@app.route('/')
def home():
    return render_template('index.html')

# ---------------- REGISTER ----------------
@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        voter_id = request.form['voter_id']

        cursor.execute("INSERT INTO voters (name, voter_id) VALUES (%s,%s)", (name, voter_id))
        connection.commit()
        return "Registered!"

    return render_template('register.html')

# ---------------- OTP ----------------
@app.route('/send_otp', methods=['POST'])
def send_otp():
    voter_id = request.form['voter_id']
    otp = str(random.randint(1000,9999))
    otp_store[voter_id] = otp
    print("OTP:", otp)
    return "OTP Sent"

@app.route('/verify_otp', methods=['POST'])
def verify_otp():
    voter_id = request.form['voter_id']
    user_otp = request.form['otp']

    if otp_store.get(voter_id) == user_otp:
        return "OTP Verified"
    return "Invalid OTP"

# ---------------- VOTE ----------------
@app.route('/vote', methods=['POST'])
def vote():
    data = request.get_json()
    candidate = data['candidate']

    cursor.execute("UPDATE candidates SET votes = votes + 1 WHERE name=%s", (candidate,))
    connection.commit()

    return "Vote Counted!"

# ---------------- RESULTS ----------------
@app.route('/results')
def results():
    cursor.execute("SELECT * FROM candidates")
    data = cursor.fetchall()
    return render_template('result.html', data=data)

# ---------------- API ----------------
@app.route('/results_data')
def results_data():
    cursor.execute("SELECT name, votes FROM candidates")
    data = cursor.fetchall()

    labels = [row[0] for row in data]
    votes = [row[1] for row in data]

    return jsonify({'labels': labels, 'votes': votes})

# ---------------- DASHBOARD ----------------
@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

# ---------------- ADMIN ----------------
@app.route('/admin', methods=['GET','POST'])
def admin():
    if request.method == 'POST':
        if request.form['username']=="admin" and request.form['password']=="admin123":
            session['admin']=True
            return redirect('/admin/dashboard')
    return render_template('admin_login.html')

@app.route('/admin/dashboard')
def admin_dashboard():
    if not session.get('admin'):
        return redirect('/admin')

    cursor.execute("SELECT * FROM candidates")
    data = cursor.fetchall()
    return render_template('admin_dashboard.html', data=data)

@app.route('/add_candidate', methods=['POST'])
def add_candidate():
    name = request.form['name']
    cursor.execute("INSERT INTO candidates (name, votes) VALUES (%s,0)", (name,))
    connection.commit()
    return redirect('/admin/dashboard')

@app.route('/reset_votes')
def reset_votes():
    cursor.execute("UPDATE candidates SET votes=0")
    connection.commit()
    return redirect('/admin/dashboard')

# ---------------- RUN ----------------
if __name__ == '__main__':
    app.run(debug=True)
