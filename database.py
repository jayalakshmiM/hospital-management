"""
database.py
Handles all SQLite database operations for the Hospital Management System.
"""

import sqlite3
from datetime import datetime

DB_NAME = "hospital.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME, check_same_thread=False)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create all required tables if they do not already exist."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            gender TEXT NOT NULL,
            phone TEXT,
            address TEXT,
            disease TEXT,
            admit_date TEXT,
            status TEXT DEFAULT 'Admitted'
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS doctors (
            doctor_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            specialization TEXT NOT NULL,
            phone TEXT,
            experience INTEGER,
            fee REAL DEFAULT 0
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS appointments (
            appointment_id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            doctor_id INTEGER NOT NULL,
            appointment_date TEXT NOT NULL,
            appointment_time TEXT NOT NULL,
            reason TEXT,
            status TEXT DEFAULT 'Scheduled',
            FOREIGN KEY (patient_id) REFERENCES patients(patient_id) ON DELETE CASCADE,
            FOREIGN KEY (doctor_id) REFERENCES doctors(doctor_id) ON DELETE CASCADE
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS billing (
            bill_id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            room_charges REAL DEFAULT 0,
            doctor_fee REAL DEFAULT 0,
            medicine_charges REAL DEFAULT 0,
            other_charges REAL DEFAULT 0,
            total REAL NOT NULL,
            bill_date TEXT NOT NULL,
            FOREIGN KEY (patient_id) REFERENCES patients(patient_id) ON DELETE CASCADE
        )
    """)

    conn.commit()
    conn.close()


def seed_sample_data():
    """Insert sample rows only if the database is empty (for demo purposes)."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM patients")
    if cur.fetchone()[0] == 0:
        sample_patients = [
            ("Arjun Kumar", 34, "Male", "9876543210", "Chennai", "Fever", "2026-07-01", "Discharged"),
            ("Priya Sharma", 28, "Female", "9876501234", "Bengaluru", "Fracture", "2026-07-05", "Admitted"),
            ("Ravi Verma", 45, "Male", "9123456780", "Hyderabad", "Diabetes", "2026-07-08", "Admitted"),
            ("Sneha Reddy", 22, "Female", "9988776655", "Chennai", "Migraine", "2026-07-10", "Discharged"),
        ]
        cur.executemany("""
            INSERT INTO patients (name, age, gender, phone, address, disease, admit_date, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, sample_patients)

        sample_doctors = [
            ("Dr. Anil Mehta", "Cardiologist", "9000011111", 12, 800),
            ("Dr. Kavita Rao", "Orthopedic", "9000022222", 8, 600),
            ("Dr. Suresh Nair", "General Physician", "9000033333", 15, 400),
            ("Dr. Meena Iyer", "Neurologist", "9000044444", 10, 900),
        ]
        cur.executemany("""
            INSERT INTO doctors (name, specialization, phone, experience, fee)
            VALUES (?, ?, ?, ?, ?)
        """, sample_doctors)

        sample_appointments = [
            (1, 3, "2026-07-12", "10:00", "Fever checkup", "Completed"),
            (2, 2, "2026-07-13", "11:30", "Fracture follow-up", "Scheduled"),
            (3, 1, "2026-07-14", "09:00", "Diabetes review", "Scheduled"),
            (4, 4, "2026-07-14", "15:00", "Migraine consult", "Scheduled"),
        ]
        cur.executemany("""
            INSERT INTO appointments (patient_id, doctor_id, appointment_date, appointment_time, reason, status)
            VALUES (?, ?, ?, ?, ?, ?)
        """, sample_appointments)

        sample_bills = [
            (1, 0, 400, 150, 50, 600, "2026-07-02"),
            (4, 0, 900, 200, 30, 1130, "2026-07-11"),
        ]
        cur.executemany("""
            INSERT INTO billing (patient_id, room_charges, doctor_fee, medicine_charges, other_charges, total, bill_date)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, sample_bills)

        conn.commit()
    conn.close()


# ---------------- PATIENTS ----------------

def add_patient(name, age, gender, phone, address, disease):
    conn = get_connection()
    conn.execute("""
        INSERT INTO patients (name, age, gender, phone, address, disease, admit_date, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, 'Admitted')
    """, (name, age, gender, phone, address, disease, datetime.now().strftime("%Y-%m-%d")))
    conn.commit()
    conn.close()


def get_patients():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM patients ORDER BY patient_id DESC")
    rows = cur.fetchall()
    conn.close()
    return rows


def update_patient_status(patient_id, status):
    conn = get_connection()
    conn.execute("UPDATE patients SET status = ? WHERE patient_id = ?", (status, patient_id))
    conn.commit()
    conn.close()


def delete_patient(patient_id):
    conn = get_connection()
    conn.execute("DELETE FROM patients WHERE patient_id = ?", (patient_id,))
    conn.commit()
    conn.close()


# ---------------- DOCTORS ----------------

def add_doctor(name, specialization, phone, experience, fee):
    conn = get_connection()
    conn.execute("""
        INSERT INTO doctors (name, specialization, phone, experience, fee)
        VALUES (?, ?, ?, ?, ?)
    """, (name, specialization, phone, experience, fee))
    conn.commit()
    conn.close()


def get_doctors():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM doctors ORDER BY doctor_id DESC")
    rows = cur.fetchall()
    conn.close()
    return rows


def delete_doctor(doctor_id):
    conn = get_connection()
    conn.execute("DELETE FROM doctors WHERE doctor_id = ?", (doctor_id,))
    conn.commit()
    conn.close()


# ---------------- APPOINTMENTS ----------------

def add_appointment(patient_id, doctor_id, date, time, reason):
    conn = get_connection()
    conn.execute("""
        INSERT INTO appointments (patient_id, doctor_id, appointment_date, appointment_time, reason, status)
        VALUES (?, ?, ?, ?, ?, 'Scheduled')
    """, (patient_id, doctor_id, date, time, reason))
    conn.commit()
    conn.close()


def get_appointments():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT a.appointment_id, p.name, d.name, a.appointment_date,
               a.appointment_time, a.reason, a.status
        FROM appointments a
        JOIN patients p ON a.patient_id = p.patient_id
        JOIN doctors d ON a.doctor_id = d.doctor_id
        ORDER BY a.appointment_date DESC, a.appointment_time DESC
    """)
    rows = cur.fetchall()
    conn.close()
    return rows


def update_appointment_status(appointment_id, status):
    conn = get_connection()
    conn.execute("UPDATE appointments SET status = ? WHERE appointment_id = ?", (status, appointment_id))
    conn.commit()
    conn.close()


# ---------------- BILLING ----------------

def add_bill(patient_id, room_charges, doctor_fee, medicine_charges, other_charges):
    total = room_charges + doctor_fee + medicine_charges + other_charges
    conn = get_connection()
    conn.execute("""
        INSERT INTO billing (patient_id, room_charges, doctor_fee, medicine_charges, other_charges, total, bill_date)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (patient_id, room_charges, doctor_fee, medicine_charges, other_charges, total,
          datetime.now().strftime("%Y-%m-%d")))
    conn.commit()
    conn.close()
    return total


def get_bills():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT b.bill_id, p.name, b.room_charges, b.doctor_fee,
               b.medicine_charges, b.other_charges, b.total, b.bill_date
        FROM billing b
        JOIN patients p ON b.patient_id = p.patient_id
        ORDER BY b.bill_id DESC
    """)
    rows = cur.fetchall()
    conn.close()
    return rows


# ---------------- DASHBOARD STATS ----------------

def get_stats():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM patients")
    total_patients = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM patients WHERE status = 'Admitted'")
    admitted = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM doctors")
    total_doctors = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM appointments WHERE status = 'Scheduled'")
    upcoming_appts = cur.fetchone()[0]

    cur.execute("SELECT COALESCE(SUM(total), 0) FROM billing")
    total_revenue = cur.fetchone()[0]

    conn.close()
    return {
        "total_patients": total_patients,
        "admitted": admitted,
        "total_doctors": total_doctors,
        "upcoming_appts": upcoming_appts,
        "total_revenue": total_revenue,
    }
