import mysql.connector
from config import DB_CONFIG, DATABASE_NAME

def server_connection():
    return mysql.connector.connect(**DB_CONFIG)

def get_connection():
    return mysql.connector.connect(**DB_CONFIG, database=DATABASE_NAME)

def initialize_database():
    con = server_connection()
    cur = con.cursor()
    cur.execute(f"CREATE DATABASE IF NOT EXISTS `{DATABASE_NAME}`")
    cur.close()
    con.close()

    con = get_connection()
    cur = con.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS students (
            student_id INT AUTO_INCREMENT PRIMARY KEY,
            roll_no VARCHAR(30) NOT NULL UNIQUE,
            name VARCHAR(120) NOT NULL,
            class_name VARCHAR(60) NOT NULL,
            phone VARCHAR(25),
            email VARCHAR(120),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            attendance_id INT AUTO_INCREMENT PRIMARY KEY,
            student_id INT NOT NULL,
            attendance_date DATE NOT NULL,
            status ENUM('Present','Absent','Leave') NOT NULL,
            remarks VARCHAR(255),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE KEY unique_student_day (student_id, attendance_date),
            FOREIGN KEY (student_id) REFERENCES students(student_id)
                ON DELETE CASCADE
        )
    """)
    con.commit()
    cur.close()
    con.close()

def query_db(sql, params=(), fetch=False):
    con = get_connection()
    cur = con.cursor(dictionary=True)
    try:
        cur.execute(sql, params)
        result = cur.fetchall() if fetch else cur.rowcount
        con.commit()
        return result
    finally:
        cur.close()
        con.close()
