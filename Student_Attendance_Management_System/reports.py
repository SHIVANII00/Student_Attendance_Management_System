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
    df["attendance_flag"] = np.where(df["status"] == "Present", 1, 0)
    excel_path = os.path.abspath("reports/attendance_report.xlsx")
    if df.empty:
        summary = pd.DataFrame(columns=["roll_no", "name", "class_name", "total_days",
                                        "present_days", "absent_days", "leave_days",
                                        "attendance_percent"])
    else:
        summary = df.groupby(["roll_no", "name", "class_name"], as_index=False).agg(
            total_days=("status", "count"),
            present_days=("status", lambda values: (values == "Present").sum()),
            absent_days=("status", lambda values: (values == "Absent").sum()),
            leave_days=("status", lambda values: (values == "Leave").sum()),
        )
        summary["attendance_percent"] = (
            100 * summary["present_days"] / summary["total_days"]
        ).round(2)
    with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Attendance Details", index=False)
        summary.to_excel(writer, sheet_name="Student Summary", index=False)
    df.to_csv(os.path.abspath("reports/attendance_report.csv"), index=False)
    return excel_path

def create_chart():
    df = attendance_dataframe()
    if df.empty:
        raise ValueError("Chart banane ke liye pehle attendance mark karein.")
    counts = df["status"].value_counts().rename_axis("status").reset_index(name="count")
    os.makedirs("reports", exist_ok=True)
    plt.figure(figsize=(8, 5), facecolor="#f3f6fb")
    ax = sns.barplot(data=counts, x="status", y="count",
                     hue="status", palette={"Present": "#4472c4", "Absent": "#d9534f", "Leave": "#f0ad4e"},
                     legend=False)
    ax.set_facecolor("#ffffff")
    plt.title("Student Attendance Summary", fontweight="bold", color="#203864")
    plt.xlabel("Attendance Status")
    plt.ylabel("Number of Records")
    plt.tight_layout(pad=1.5)
    path = os.path.abspath("reports/attendance_summary.png")
    plt.savefig(path, dpi=150)
    plt.close()
    return path
