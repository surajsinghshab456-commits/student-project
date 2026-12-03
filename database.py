"""SQLite persistence and sample-data initialization."""
from pathlib import Path
import sqlite3
import random
import os
from datetime import date, timedelta
import pandas as pd
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")

configured_db_path = os.getenv("DATABASE_PATH", "data/students.db")
DB_PATH = Path(configured_db_path)
if not DB_PATH.is_absolute():
    DB_PATH = Path(__file__).parent / DB_PATH

def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    with get_connection() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS students(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            roll_no TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            course TEXT NOT NULL,
            semester INTEGER NOT NULL,
            department TEXT NOT NULL,
            contact TEXT DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS attendance(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
            attendance_date TEXT NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('Present','Absent','Leave')),
            UNIQUE(student_id, attendance_date)
        );
        CREATE TABLE IF NOT EXISTS subjects(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        );
        CREATE TABLE IF NOT EXISTS marks(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
            subject_id INTEGER NOT NULL REFERENCES subjects(id) ON DELETE CASCADE,
            exam_name TEXT NOT NULL,
            marks REAL NOT NULL CHECK(marks >= 0),
            max_marks REAL NOT NULL CHECK(max_marks > 0 AND marks <= max_marks),
            exam_date TEXT NOT NULL,
            UNIQUE(student_id, subject_id, exam_name)
        );
        """)
        count = conn.execute("SELECT COUNT(*) FROM students").fetchone()[0]
        if count == 0:
            _seed(conn)

def _seed(conn):
    random.seed(42)
    first = ["Aarav","Vivaan","Aditya","Vihaan","Arjun","Sai","Reyansh","Ayaan","Krishna","Ishaan",
             "Ananya","Diya","Aadhya","Saanvi","Pari","Myra","Ira","Kiara","Riya","Meera",
             "Kabir","Advait","Dhruv","Rohan","Kavya","Tara","Nisha","Ishita","Prisha","Anika"]
    last = ["Sharma","Verma","Gupta","Mehta","Singh","Kumar","Agarwal","Jain","Yadav","Malhotra"]
    subjects = ["Financial Accounting","Business Economics","Business Mathematics","Marketing Management","Business Communication"]
    for s in subjects:
        conn.execute("INSERT OR IGNORE INTO subjects(name) VALUES(?)",(s,))
    subject_map = {r["name"]:r["id"] for r in conn.execute("SELECT * FROM subjects")}
    today = date.today()
    for i in range(50):
        name = f"{first[i % len(first)]} {last[(i*3) % len(last)]}"
        roll = f"BA{2024}{i+1:03d}"
        cur = conn.execute("""INSERT INTO students(roll_no,name,course,semester,department,contact)
            VALUES(?,?,?,?,?,?)""",(roll,name,"BBA",random.choice([2,3,4]),"Management",f"98{random.randint(10000000,99999999)}"))
        sid=cur.lastrowid
        base_score=random.randint(32,94)
        for j,sub in enumerate(subjects):
            score=max(8,min(100,base_score+random.randint(-18,14)))
            conn.execute("""INSERT INTO marks(student_id,subject_id,exam_name,marks,max_marks,exam_date)
                VALUES(?,?,?,?,?,?)""",(sid,subject_map[sub],"Internal Assessment",score,100,(today-timedelta(days=35)).isoformat()))
        for d in range(1,31):
            dt=today-timedelta(days=30-d)
            status="Present" if random.random() < random.uniform(.62,.98) else "Absent"
            conn.execute("""INSERT OR IGNORE INTO attendance(student_id,attendance_date,status)
                VALUES(?,?,?)""",(sid,dt.isoformat(),status))

def query_df(sql, params=()):
    with get_connection() as conn:
        return pd.read_sql_query(sql, conn, params=params)

def add_student(roll_no,name,course,semester,department,contact=""):
    with get_connection() as conn:
        conn.execute("INSERT INTO students(roll_no,name,course,semester,department,contact) VALUES(?,?,?,?,?,?)",
                     (roll_no.strip(),name.strip(),course.strip(),int(semester),department.strip(),contact.strip()))

def update_student(student_id,roll_no,name,course,semester,department,contact=""):
    with get_connection() as conn:
        conn.execute("""UPDATE students SET roll_no=?,name=?,course=?,semester=?,department=?,contact=? WHERE id=?""",
                     (roll_no.strip(),name.strip(),course.strip(),int(semester),department.strip(),contact.strip(),int(student_id)))

def delete_student(student_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM students WHERE id=?",(int(student_id),))

def get_students():
    return query_df("SELECT * FROM students ORDER BY roll_no")

def save_attendance(student_id, attendance_date, status):
    with get_connection() as conn:
        conn.execute("""INSERT INTO attendance(student_id,attendance_date,status) VALUES(?,?,?)
            ON CONFLICT(student_id,attendance_date) DO UPDATE SET status=excluded.status""",
            (int(student_id),str(attendance_date),status))

def save_mark(student_id, subject, exam_name, marks, max_marks, exam_date):
    with get_connection() as conn:
        conn.execute("INSERT OR IGNORE INTO subjects(name) VALUES(?)",(subject.strip(),))
        subject_id=conn.execute("SELECT id FROM subjects WHERE name=?",(subject.strip(),)).fetchone()[0]
        conn.execute("""INSERT INTO marks(student_id,subject_id,exam_name,marks,max_marks,exam_date)
            VALUES(?,?,?,?,?,?) ON CONFLICT(student_id,subject_id,exam_name)
            DO UPDATE SET marks=excluded.marks,max_marks=excluded.max_marks,exam_date=excluded.exam_date""",
            (int(student_id),subject_id,exam_name.strip(),float(marks),float(max_marks),str(exam_date)))

def import_students(df):
    """Import students from CSV/XLSX; required columns: roll_no,name."""
    df=df.copy()
    df.columns=[str(c).strip().lower().replace(" ","_") for c in df.columns]
    required={"roll_no","name"}
    if not required.issubset(df.columns):
        raise ValueError("File must contain at least roll_no and name columns.")
    added=0
    with get_connection() as conn:
        for _,r in df.iterrows():
            if pd.isna(r.get("roll_no")) or pd.isna(r.get("name")): continue
            conn.execute("""INSERT OR IGNORE INTO students(roll_no,name,course,semester,department,contact)
                VALUES(?,?,?,?,?,?)""",(str(r["roll_no"]),str(r["name"]),str(r.get("course","BBA")),
                int(r.get("semester",3)) if pd.notna(r.get("semester",3)) else 3,
                str(r.get("department","Management")),str(r.get("contact",""))))
            added += conn.execute("SELECT changes()").fetchone()[0]
    return added
