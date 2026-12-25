import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from database import initialize_database, query_db
from reports import export_report, create_chart

BG = "#f3f6fb"
NAVY = "#203864"
BLUE = "#4472c4"

class AttendanceApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Student Attendance Management System")
        self.geometry("1150x720")
        self.minsize(950, 600)
        self.configure(bg=BG)
        try:
            initialize_database()
        except Exception as exc:
            messagebox.showerror(
                "Database connection failed",
                "MySQL connect nahi ho paya.\n\n"
                "config.py mein password check karein aur MySQL Server start karein.\n\n"
                f"Details: {exc}"
            )
            self.destroy()
            return
        self.build_layout()

    def build_layout(self):
        header = tk.Frame(self, bg=NAVY, height=72)
        header.pack(fill="x")
        tk.Label(header, text="STUDENT ATTENDANCE MANAGEMENT SYSTEM",
                 bg=NAVY, fg="white", font=("Arial", 19, "bold")).pack(
                     side="left", padx=22, pady=20)

        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=16, pady=16)
        sidebar = tk.Frame(body, bg="#dce6f1", width=215)
        sidebar.pack(side="left", fill="y", padx=(0, 14))
        sidebar.pack_propagate(False)
        self.content = tk.Frame(body, bg="white")
        self.content.pack(side="left", fill="both", expand=True)

        menu = [
            ("Dashboard", self.dashboard),
            ("Add / View Students", self.students_page),
            ("Mark Attendance", self.mark_page),
            ("Attendance Records", self.records_page),
            ("Reports & Analytics", self.reports_page),
        ]
        for label, command in menu:
            tk.Button(sidebar, text=label, command=command, anchor="w",
                      font=("Arial", 11), bg="#dce6f1", fg="#172b4d",
                      relief="flat", padx=16, pady=15).pack(fill="x", padx=8, pady=5)
        self.dashboard()

    def clear(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    def heading(self, title, subtitle=None):
        self.clear()
        tk.Label(self.content, text=title, bg="white", fg=NAVY,
                 font=("Arial", 20, "bold")).pack(anchor="w", padx=22, pady=(20, 4))
        if subtitle:
            tk.Label(self.content, text=subtitle, bg="white", fg="#667085",
                     font=("Arial", 10)).pack(anchor="w", padx=23, pady=(0, 12))

    def make_table(self, columns, parent=None, height=15):
        parent = parent or self.content
        wrap = tk.Frame(parent, bg="white")
        wrap.pack(fill="both", expand=True, padx=20, pady=12)
        tree = ttk.Treeview(wrap, columns=columns, show="headings", height=height)
        for col in columns:
            tree.heading(col, text=col.replace("_", " ").title())
            tree.column(col, width=130, anchor="center")
        yscroll = ttk.Scrollbar(wrap, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=yscroll.set)
        tree.pack(side="left", fill="both", expand=True)
        yscroll.pack(side="right", fill="y")
        return tree

    def dashboard(self):
        self.heading("Dashboard", "Student attendance overview")
        try:
            total = query_db("SELECT COUNT(*) AS n FROM students", fetch=True)[0]["n"]
            today_present = query_db(
                "SELECT COUNT(*) AS n FROM attendance WHERE attendance_date=%s AND status='Present'",
                (date.today(),), True)[0]["n"]
            today_absent = query_db(
                "SELECT COUNT(*) AS n FROM attendance WHERE attendance_date=%s AND status='Absent'",
                (date.today(),), True)[0]["n"]
            today_marked = query_db(
                "SELECT COUNT(*) AS n FROM attendance WHERE attendance_date=%s",
                (date.today(),), True)[0]["n"]
        except Exception as exc:
            messagebox.showerror("Error", str(exc)); return

        cards = tk.Frame(self.content, bg="white")
        cards.pack(fill="x", padx=16, pady=22)
        for title, value in [
            ("Total Students", total), ("Present Today", today_present),
            ("Absent Today", today_absent), ("Marked Today", today_marked)
        ]:
            card = tk.Frame(cards, bg="#eaf1fb", padx=15, pady=22)
            card.pack(side="left", fill="both", expand=True, padx=7)
            tk.Label(card, text=title, bg="#eaf1fb", fg="#344054",
                     font=("Arial", 11)).pack()
            tk.Label(card, text=str(value), bg="#eaf1fb", fg=NAVY,
                     font=("Arial", 22, "bold")).pack(pady=8)
        tk.Label(self.content,
                 text=f"Today: {date.today().strftime('%d %B %Y')}",
                 bg="white", fg="#344054", font=("Arial", 12)).pack(
                     anchor="w", padx=24, pady=15)
        tk.Label(self.content,
                 text="Use the left menu to add students, mark daily attendance and view reports.",
                 bg="white", fg="#667085", font=("Arial", 11), wraplength=700,
                 justify="left").pack(anchor="w", padx=24)

    def students_page(self):
        self.heading("Student Management", "Add a student and view registered student records.")
        form = tk.Frame(self.content, bg="white")
        form.pack(fill="x", padx=20, pady=8)
        fields = [("Roll No", 16), ("Student Name", 22), ("Class", 16),
                  ("Phone", 16), ("Email", 22)]
        entries = {}
        for i, (label, width) in enumerate(fields):
            tk.Label(form, text=label, bg="white").grid(row=0, column=i, sticky="w", padx=4)
            entry = tk.Entry(form, width=width)
            entry.grid(row=1, column=i, padx=4, pady=6)
            entries[label] = entry

        tree = self.make_table(("student_id", "roll_no", "name", "class_name", "phone", "email"))

        def refresh():
            tree.delete(*tree.get_children())
            rows = query_db("SELECT * FROM students ORDER BY student_id DESC", fetch=True)
            for row in rows:
                tree.insert("", "end", values=(
                    row["student_id"], row["roll_no"], row["name"],
                    row["class_name"], row["phone"] or "", row["email"] or ""
                ))

        def add_student():
            try:
                roll = entries["Roll No"].get().strip()
                name = entries["Student Name"].get().strip()
                class_name = entries["Class"].get().strip()
                if not roll or not name or not class_name:
                    raise ValueError("Roll No, Student Name aur Class zaroor bharein.")
                query_db(
                    "INSERT INTO students(roll_no,name,class_name,phone,email) VALUES(%s,%s,%s,%s,%s)",
                    (roll, name, class_name, entries["Phone"].get().strip(),
                     entries["Email"].get().strip())
                )
                messagebox.showinfo("Success", "Student added successfully.")
                for entry in entries.values():
                    entry.delete(0, "end")
                refresh()
            except Exception as exc:
                messagebox.showerror("Could not add student", str(exc))

        tk.Button(form, text="Add Student", command=add_student,
                  bg=NAVY, fg="white", padx=12).grid(row=1, column=len(fields), padx=8)
        tk.Button(form, text="Refresh", command=refresh).grid(row=1, column=len(fields)+1)
        refresh()

    def mark_page(self):
        self.heading("Mark Attendance", "Select a student, date and attendance status.")
        form = tk.Frame(self.content, bg="white")
        form.pack(fill="x", padx=22, pady=15)
        students = query_db("SELECT student_id, roll_no, name FROM students ORDER BY roll_no", fetch=True)
        if not students:
            tk.Label(form, text="Pehle Add / View Students page se student add karein.",
                     bg="white", fg="#b42318", font=("Arial", 12)).pack(anchor="w")
            return

        options = [f'{s["student_id"]} | {s["roll_no"]} | {s["name"]}' for s in students]
        tk.Label(form, text="Student", bg="white").grid(row=0, column=0, sticky="w", padx=5)
        selected = tk.StringVar(value=options[0])
        ttk.Combobox(form, textvariable=selected, values=options,
                     state="readonly", width=38).grid(row=1, column=0, padx=5, pady=6)

        tk.Label(form, text="Date (YYYY-MM-DD)", bg="white").grid(row=0, column=1, sticky="w", padx=5)
        date_entry = tk.Entry(form, width=18)
        date_entry.insert(0, date.today().isoformat())
        date_entry.grid(row=1, column=1, padx=5, pady=6)

        tk.Label(form, text="Status", bg="white").grid(row=0, column=2, sticky="w", padx=5)
        status = tk.StringVar(value="Present")
        ttk.Combobox(form, textvariable=status, values=["Present", "Absent", "Leave"],
                     state="readonly", width=14).grid(row=1, column=2, padx=5, pady=6)

        tk.Label(form, text="Remarks (optional)", bg="white").grid(row=0, column=3, sticky="w", padx=5)
        remarks = tk.Entry(form, width=22)
        remarks.grid(row=1, column=3, padx=5, pady=6)

        def save():
            try:
                student_id = int(selected.get().split("|")[0].strip())
                selected_date = date.fromisoformat(date_entry.get().strip())
                query_db("""
                    INSERT INTO attendance(student_id,attendance_date,status,remarks)
                    VALUES(%s,%s,%s,%s)
                    ON DUPLICATE KEY UPDATE status=VALUES(status), remarks=VALUES(remarks)
                """, (student_id, selected_date, status.get(), remarks.get().strip()))
                messagebox.showinfo("Saved", "Attendance successfully save ho gayi.")
            except Exception as exc:
                messagebox.showerror("Attendance error", str(exc))

        tk.Button(form, text="Save Attendance", command=save,
                  bg=NAVY, fg="white", padx=14, pady=7).grid(row=1, column=4, padx=12)

    def records_page(self):
        self.heading("Attendance Records", "All saved attendance entries.")
        tree = self.make_table(("attendance_id", "roll_no", "name", "class_name",
                                "attendance_date", "status", "remarks"))
        rows = query_db("""
            SELECT a.attendance_id, s.roll_no, s.name, s.class_name,
                   a.attendance_date, a.status, a.remarks
            FROM attendance a JOIN students s ON s.student_id=a.student_id
            ORDER BY a.attendance_date DESC, s.roll_no
        """, fetch=True)
        for row in rows:
            tree.insert("", "end", values=tuple(row[c] for c in (
                "attendance_id", "roll_no", "name", "class_name",
                "attendance_date", "status", "remarks")))

    def reports_page(self):
        self.heading("Reports & Analytics", "Export attendance records and view attendance percentages.")
        actions = tk.Frame(self.content, bg="white")
        actions.pack(fill="x", padx=22, pady=12)
        tk.Button(actions, text="Export Excel / CSV Report", command=self.export,
                  bg=NAVY, fg="white", padx=14, pady=10).pack(anchor="w", pady=7)
        tk.Button(actions, text="Create Attendance Chart", command=self.chart,
                  bg=BLUE, fg="white", padx=14, pady=10).pack(anchor="w", pady=7)

        tree = self.make_table(("roll_no", "name", "class_name", "total_days",
                                "present_days", "attendance_percent"))
        rows = query_db("""
            SELECT s.roll_no, s.name, s.class_name,
                   COUNT(a.attendance_id) AS total_days,
                   SUM(CASE WHEN a.status='Present' THEN 1 ELSE 0 END) AS present_days,
                   ROUND(100.0 * SUM(CASE WHEN a.status='Present' THEN 1 ELSE 0 END)
                         / NULLIF(COUNT(a.attendance_id),0), 2) AS attendance_percent
            FROM students s LEFT JOIN attendance a ON s.student_id=a.student_id
            GROUP BY s.student_id, s.roll_no, s.name, s.class_name
            ORDER BY s.roll_no
        """, fetch=True)
        for row in rows:
            tree.insert("", "end", values=(
                row["roll_no"], row["name"], row["class_name"], row["total_days"],
                row["present_days"] or 0,
                f'{row["attendance_percent"] or 0}%'
            ))

    def export(self):
        try:
            path = export_report()
            messagebox.showinfo("Report ready", f"Excel aur CSV report reports folder mein save ho gayi.\n\n{path}")
        except Exception as exc:
            messagebox.showerror("Export error", str(exc))

    def chart(self):
        try:
            path = create_chart()
            messagebox.showinfo("Chart ready", f"Chart save ho gaya:\n{path}")
        except Exception as exc:
            messagebox.showerror("Chart error", str(exc))

if __name__ == "__main__":
    app = AttendanceApp()
    app.mainloop()
