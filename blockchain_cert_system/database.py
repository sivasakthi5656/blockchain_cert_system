import sqlite3
import hashlib
import os
from datetime import datetime


DATABASE = "academic_certs.db"


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    c = conn.cursor()

    # Institutions table
    c.execute('''
        CREATE TABLE IF NOT EXISTS institutions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            address TEXT,
            phone TEXT,
            logo TEXT,
            is_verified INTEGER DEFAULT 1,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Students table
    c.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            student_id TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            dob TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Certificates table
    c.execute('''
        CREATE TABLE IF NOT EXISTS certificates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            certificate_id TEXT UNIQUE NOT NULL,
            student_id TEXT NOT NULL,
            student_name TEXT NOT NULL,
            student_email TEXT NOT NULL,
            institution_id INTEGER NOT NULL,
            institution_name TEXT NOT NULL,
            degree TEXT NOT NULL,
            major TEXT NOT NULL,
            graduation_date TEXT NOT NULL,
            gpa TEXT,
            honors TEXT,
            blockchain_hash TEXT UNIQUE NOT NULL,
            block_index INTEGER,
            status TEXT DEFAULT 'active',
            issued_at TEXT DEFAULT CURRENT_TIMESTAMP,
            revoked_at TEXT,
            revocation_reason TEXT,
            FOREIGN KEY (institution_id) REFERENCES institutions(id)
        )
    ''')

    # Verification logs table
    c.execute('''
        CREATE TABLE IF NOT EXISTS verification_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            certificate_id TEXT NOT NULL,
            verifier_email TEXT,
            verifier_name TEXT,
            verification_result TEXT NOT NULL,
            ip_address TEXT,
            verified_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Admin table
    c.execute('''
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Insert default admin
    admin_pass = hashlib.sha256("admin123".encode()).hexdigest()
    c.execute("INSERT OR IGNORE INTO admins (username, password) VALUES (?, ?)",
              ("admin", admin_pass))

    # Insert sample institution
    inst_pass = hashlib.sha256("inst123".encode()).hexdigest()
    c.execute("""
        INSERT OR IGNORE INTO institutions (name, email, password, address, phone)
        VALUES (?, ?, ?, ?, ?)
    """, (
        "ABC University",
        "institution@abc.edu",
        inst_pass,
        "123 University Ave, City",
        "+1-234-567-8900"
    ))

    conn.commit()
    conn.close()
    print("✅ Database initialized successfully!")


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def generate_certificate_id(student_id, institution_id, degree):
    raw = f"{student_id}{institution_id}{degree}{datetime.utcnow().timestamp()}"
    return "CERT-" + hashlib.md5(raw.encode()).hexdigest()[:12].upper()


if __name__ == "__main__":
    init_db()
