from flask import Flask, render_template, request, redirect, url_for, session, flash, Response
import mysql.connector
from datetime import date
import csv

app = Flask(__name__)
app.secret_key = 'supersecretkey'  # Required for Flash Messages & Login

# --- DATABASE CONFIGURATION ---
db_config = {
    'host': "localhost",
    'user': "project_admin",   
    'password': "12345",       
    'database': "sms_db"
}

def get_db_connection():
    return mysql.connector.connect(**db_config)

# --- 1. LOGIN & LOGOUT ---
@app.route('/')
def home():
    if 'user' in session: return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = request.form['password']
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s", (username, password))
    user = cursor.fetchone()
    conn.close()

    if user:
        session['user'] = user['username']
        flash("Login Successful! Welcome back.", "success") # <--- NEW
        return redirect(url_for('dashboard'))
    else:
        flash("Invalid Username or Password!", "danger")    # <--- NEW
        return redirect(url_for('home'))

@app.route('/logout')
def logout():
    session.pop('user', None)
    flash("You have been logged out.", "info")
    return redirect(url_for('home'))

# --- 2. DASHBOARD ---
@app.route('/dashboard')
def dashboard():
    if 'user' not in session: return redirect(url_for('home'))
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM students")
    student_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM marks")
    marks_count = cursor.fetchone()[0]
    
    # Get Recent 5 Students
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM students ORDER BY id DESC LIMIT 5")
    recent_students = cursor.fetchall()
    
    conn.close()
    return render_template('dashboard.html', student_count=student_count, marks_count=marks_count, recent_students=recent_students)

# --- 3. STUDENTS (View, Add, Edit, Delete) ---
@app.route('/students')
def view_students():
    if 'user' not in session: return redirect(url_for('home'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    search_query = request.args.get('q')
    if search_query:
        sql = "SELECT * FROM students WHERE fname LIKE %s OR lname LIKE %s OR dept LIKE %s"
        wildcard = f"%{search_query}%"
        cursor.execute(sql, (wildcard, wildcard, wildcard))
    else:
        cursor.execute("SELECT * FROM students")
    
    students = cursor.fetchall()
    conn.close()
    return render_template('view_students.html', students=students)

@app.route('/add_student', methods=['GET', 'POST'])
def add_student():
    if 'user' not in session: return redirect(url_for('home'))
    
    if request.method == 'POST':
        fname = request.form['fname']
        lname = request.form['lname']
        email = request.form['email']
        dept = request.form['dept']
        
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO students (fname, lname, email, dept) VALUES (%s, %s, %s, %s)", (fname, lname, email, dept))
            conn.commit()
            flash("Student added successfully!", "success") # <--- NEW
            return redirect(url_for('view_students'))
        except mysql.connector.Error as err:
            flash(f"Error: {err}", "danger")
            return redirect(url_for('add_student'))
        finally:
            conn.close()

    return render_template('add_student.html')

@app.route('/edit_student/<int:id>', methods=['GET', 'POST'])
def edit_student(id):
    if 'user' not in session: return redirect(url_for('home'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    if request.method == 'POST':
        fname = request.form['fname']
        lname = request.form['lname']
        email = request.form['email']
        dept = request.form['dept']
        
        cursor.execute("UPDATE students SET fname=%s, lname=%s, email=%s, dept=%s WHERE id=%s", (fname, lname, email, dept, id))
        conn.commit()
        conn.close()
        flash("Student details updated!", "success") # <--- NEW
        return redirect(url_for('view_students'))

    cursor.execute("SELECT * FROM students WHERE id=%s", (id,))
    student = cursor.fetchone()
    conn.close()
    return render_template('edit_student.html', student=student)

@app.route('/delete_student/<int:id>')
def delete_student(id):
    if 'user' not in session: return redirect(url_for('home'))
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM students WHERE id=%s", (id,))
    conn.commit()
    conn.close()
    flash("Student deleted permanently.", "danger") # <--- NEW
    return redirect(url_for('view_students'))

@app.route('/export_students')
def export_students():
    if 'user' not in session: return redirect(url_for('home'))
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()
    conn.close()
    
    def generate():
        data = [['ID', 'First Name', 'Last Name', 'Email', 'Department']]
        for student in students:
            data.append([student[0], student[1], student[2], student[3], student[4]])
        for row in data:
            yield ','.join(str(item) for item in row) + '\n'

    return Response(generate(), mimetype='text/csv', headers={"Content-Disposition": "attachment;filename=students_list.csv"})

# --- 4. MARKS & ATTENDANCE ---
@app.route('/add_marks/<int:student_id>', methods=['GET', 'POST'])
def add_marks(student_id):
    if 'user' not in session: return redirect(url_for('home'))
    
    if request.method == 'POST':
        subject = request.form['subject']
        score = request.form['score']
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO marks (student_id, subject, score) VALUES (%s, %s, %s)", (student_id, subject, score))
        conn.commit()
        conn.close()
        flash("Marks added successfully!", "success")
        return redirect(url_for('view_students'))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM students WHERE id=%s", (student_id,))
    student = cursor.fetchone()
    conn.close()
    return render_template('add_marks.html', student=student)

@app.route('/view_marks/<int:student_id>')
def view_marks(student_id):
    if 'user' not in session: return redirect(url_for('home'))
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM students WHERE id=%s", (student_id,))
    student = cursor.fetchone()
    cursor.execute("SELECT * FROM marks WHERE student_id=%s", (student_id,))
    marks = cursor.fetchall()
    conn.close()
    return render_template('view_marks.html', student=student, marks=marks)

@app.route('/attendance/<int:student_id>', methods=['GET', 'POST'])
def mark_attendance(student_id):
    if 'user' not in session: return redirect(url_for('home'))
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM students WHERE id=%s", (student_id,))
    student = cursor.fetchone()
    
    if request.method == 'POST':
        att_date = request.form['date']
        status = request.form['status']
        cursor.execute("SELECT * FROM attendance WHERE student_id=%s AND date=%s", (student_id, att_date))
        existing = cursor.fetchone()
        if existing:
            cursor.execute("UPDATE attendance SET status=%s WHERE id=%s", (status, existing['id']))
        else:
            cursor.execute("INSERT INTO attendance (student_id, date, status) VALUES (%s, %s, %s)", (student_id, att_date, status))
        conn.commit()
        flash("Attendance updated!", "success")

    cursor.execute("SELECT * FROM attendance WHERE student_id=%s ORDER BY date DESC", (student_id,))
    history = cursor.fetchall()
    conn.close()
    return render_template('attendance.html', student=student, history=history, today=date.today())

if __name__ == '__main__':
    app.run(debug=True)