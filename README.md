# 🎓 Student Management System (SMS)

A full-stack web application for managing student records, marks, and attendance — built with Python Flask and MySQL.

## 🔗 Live Demo
Developed and tested locally using Flask, with temporary public access provided through Ngrok for demonstration purposes.

## 📸 Screenshots
<img width="1512" height="803" alt="image" src="https://github.com/user-attachments/assets/86dad6b6-4d7c-4d7b-b1f8-a41c3a3d4e11" />
<img width="1512" height="803" alt="image" src="https://github.com/user-attachments/assets/ea9857b6-6a0d-4a65-a698-e87bb2bdb315" />
<img width="1512" height="803" alt="image" src="https://github.com/user-attachments/assets/4e782aae-8565-41dd-be24-ae8664fc0f3b" />
> Admin dashboard | Student records | Add Student

## ✨ Features

- 🔐 **Admin Login/Logout** — secure session-based authentication
- 📊 **Dashboard** — real-time overview of total students, marks entries, and system status
- 👤 **Student Management** — add, view, edit, and delete student records
- 🏫 **Department Support** — Computer Science, Information Technology, Electronics
- 📝 **Marks Module** — add subject-wise scores per student
- 📋 **Report Card** — auto-generated pass/fail results per student per subject
- 📅 **Attendance Tracking** — mark and view student attendance
- 🔍 **Search** — search students by name or department

## 🛠️ Tech Stack

### Frontend
- HTML5
- CSS3
- JavaScript

### Backend
- Python
- Flask

### Database
- MySQL

---

## 📁 Project Structure

```
Student-Management-System/
├── app.py              # Main Flask application & all routes
├── static/
│   └── style.css       # Styling for all pages
└── templates/
    ├── login.html
    ├── dashboard.html
    ├── add_student.html
    ├── view_students.html
    ├── edit_student.html
    ├── add_marks.html
    ├── view_marks.html
    └── attendance.html
```

## ⚙️ How to Run Locally

1. Clone the repository
   ```bash
   git clone https://github.com/Rathore1102/Student-Management-System.git
   cd Student-Management-System
   ```

2. Install dependencies
   ```bash
   pip install flask mysql-connector-python
   ```

3. Set up the MySQL database
   ```sql
   CREATE DATABASE sms_db;
   ```

4. Run the app
   ```bash
   python app.py
   ```

5. Open `http://localhost:5000` in your browser

## 💡 What I Learned

- Building multi-page web apps with Python Flask
- Designing relational database schemas with MySQL
- Implementing session-based authentication
- Connecting backend routes to a live database
- Deploying a local Flask app using Ngrok
