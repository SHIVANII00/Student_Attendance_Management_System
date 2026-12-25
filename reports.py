import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from database import query_db

def attendance_dataframe():
    rows = query_db("""
        SELECT s.roll_no, s.name, s.class_name, a.attendance_date,
               a.status, a.remarks
        FROM attendance a
        JOIN students s ON s.student_id=a.student_id
        ORDER BY a.attendance_date, s.roll_no
    """, fetch=True)
    return pd.DataFrame(rows, columns=[
        "roll_no", "name", "class_name", "attendance_date", "status", "remarks"
    ])

def export_report():
    df = attendance_dataframe()
    os.makedirs("reports", exist_ok=True)
    if not df.empty:
        df["attendance_flag"] = np.where(df["status"] == "Present", 1, 0)
    else:
        df["attendance_flag"] = pd.Series(dtype="int64")
    excel_path = os.path.abspath("reports/attendance_report.xlsx")
    df.to_excel(excel_path, index=False)
    df.to_csv(os.path.abspath("reports/attendance_report.csv"), index=False)
    return excel_path

def create_chart():
    df = attendance_dataframe()
    if df.empty:
        raise ValueError("Chart banane ke liye pehle attendance mark karein.")
    counts = df["status"].value_counts().rename_axis("status").reset_index(name="count")
    os.makedirs("reports", exist_ok=True)
    plt.figure(figsize=(8, 5))
    sns.barplot(data=counts, x="status", y="count")
    plt.title("Student Attendance Summary")
    plt.xlabel("Attendance Status")
    plt.ylabel("Number of Records")
    plt.tight_layout()
    path = os.path.abspath("reports/attendance_summary.png")
    plt.savefig(path, dpi=150)
    plt.close()
    return path
