import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from database import initialize_database, query_db
from reports import export_report, create_chart

BG = "#f3f6fb"
NAVY = "#203864"
BLUE = "#4472c4"
INK = "#172b4d"
MUTED = "#667085"
CARD = "#ffffff"

class AttendanceApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Student Attendance Management System")
        self.geometry("1150x720")
        self.minsize(950, 600)
        self.configure(bg=BG)
        self.option_add("*Font", "Arial 10")
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Treeview", background=CARD, fieldbackground=CARD,
                        foreground=INK, rowheight=30, borderwidth=0)
        style.configure("Treeview.Heading", background="#eaf1fb", foreground=NAVY,
                        font=("Arial", 10, "bold"), padding=(8, 8))
        style.map("Treeview", background=[("selected", BLUE)],
                  foreground=[("selected", "white")])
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
        header = tk.Frame(self, bg=NAVY, height=76)
        header.pack(fill="x")
        tk.Label(header, text="STUDENT ATTENDANCE",
                 bg=NAVY, fg="white", font=("Arial", 19, "bold")).pack(
                     side="left", padx=22, pady=(12, 0))
        tk.Label(header, text="Management dashboard",
                 bg=NAVY, fg="#dbeafe", font=("Arial", 10)).pack(
                     side="left", padx=(0, 10), pady=(20, 0))

        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=16, pady=16)
        sidebar = tk.Frame(body, bg="#e5edf7", width=220)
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
        tk.Label(sidebar, text="WORKSPACE", bg="#e5edf7", fg=MUTED,
                 font=("Arial", 9, "bold")).pack(anchor="w", padx=18, pady=(18, 8))
        for label, command in menu:
            tk.Button(sidebar, text=label, command=command, anchor="w",
                      font=("Arial", 11, "bold"), bg="#e5edf7", fg=INK,
                      activebackground="#d4e2f4", relief="flat",
                      padx=16, pady=13, cursor="hand2").pack(fill="x", padx=8, pady=3)
        self.dashboard()

    def clear(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    def heading(self, title, subtitle=None):
        self.clear()
        tk.Label(self.content, text=title, bg="white", fg=NAVY,
                 font=("Arial", 21, "bold")).pack(anchor="w", padx=22, pady=(20, 4))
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
        self.heading("Student Management", "Add, find, update or remove student records.")
        form = tk.Frame(self.content, bg="#f7f9fc", padx=12, pady=10)
        form.pack(fill="x", padx=20, pady=(4, 8))
        fields = [("Roll No", 14), ("Student Name", 20), ("Class", 14),
                  ("Phone", 15), ("Email", 22)]
        entries = {}
        for i, (label, width) in enumerate(fields):
            tk.Label(form, text=label, bg="#f7f9fc", fg=INK,
                     font=("Arial", 9, "bold")).grid(row=0, column=i, sticky="w", padx=4)
            entry = tk.Entry(form, width=width, relief="solid", bd=1)
            entry.grid(row=1, column=i, padx=4, pady=6, ipady=4)
            entries[label] = entry

        actions = tk.Frame(form, bg="#f7f9fc")
        actions.grid(row=1, column=len(fields), padx=5)
        state = {"student_id": None}
        save_button = tk.Button(actions, text="Add Student", bg=NAVY, fg="white",
                                relief="flat", padx=12, pady=7, cursor="hand2")
        save_button.pack(side="left", padx=3)
        tk.Button(actions, text="Clear", command=lambda: clear_form(),
                  relief="flat", padx=10, pady=7, cursor="hand2").pack(side="left", padx=3)

        searchbar = tk.Frame(self.content, bg="white")
        searchbar.pack(fill="x", padx=20, pady=4)
        tk.Label(searchbar, text="Search students", bg="white", fg=INK,
                 font=("Arial", 10, "bold")).pack(side="left", padx=(0, 8))
        search = tk.Entry(searchbar, width=38, relief="solid", bd=1)
        search.pack(side="left", ipady=4)
        tk.Label(searchbar, text="Search by roll, name, class, phone or email",
                 bg="white", fg=MUTED).pack(side="left", padx=10)

        tree = self.make_table(("student_id", "roll_no", "name", "class_name", "phone", "email"))
        tree.column("student_id", width=75)
        tree.column("name", width=190)
        tree.column("email", width=210)

        def clear_form():
            state["student_id"] = None
            for entry in entries.values():
                entry.delete(0, "end")
            save_button.config(text="Add Student")
            tree.selection_remove(tree.selection())

        def refresh(*_):
            try:
                tree.delete(*tree.get_children())
                term = search.get().strip()
                like = f"%{term}%"
                rows = query_db("""
                    SELECT * FROM students
                    WHERE %s='' OR roll_no LIKE %s OR name LIKE %s OR class_name LIKE %s
                       OR phone LIKE %s OR email LIKE %s
                    ORDER BY student_id DESC
                """, (term, like, like, like, like, like), True)
                for row in rows:
                    tree.insert("", "end", values=(row["student_id"], row["roll_no"],
                        row["name"], row["class_name"], row["phone"] or "", row["email"] or ""))
            except Exception as exc:
                messagebox.showerror("Student list error", str(exc))

        def select_student(_event=None):
            selected = tree.selection()
            if not selected:
                return
            values = tree.item(selected[0], "values")
            state["student_id"] = int(values[0])
            for key, value in zip(fields, values[1:]):
                entries[key[0]].delete(0, "end")
                entries[key[0]].insert(0, value)
            save_button.config(text="Save Changes")

        def save_student():
            try:
                values = [entries[label].get().strip() for label, _ in fields]
                roll, name, class_name, phone, email = values
                if not roll or not name or not class_name:
                    raise ValueError("Roll No, Student Name aur Class zaroor bharein.")
                if state["student_id"]:
                    query_db("""UPDATE students SET roll_no=%s,name=%s,class_name=%s,
                        phone=%s,email=%s WHERE student_id=%s""",
                        (roll, name, class_name, phone, email, state["student_id"]))
                    messagebox.showinfo("Updated", "Student details updated successfully.")
                else:
                    query_db("""INSERT INTO students(roll_no,name,class_name,phone,email)
                        VALUES(%s,%s,%s,%s,%s)""", (roll, name, class_name, phone, email))
                    messagebox.showinfo("Added", "Student added successfully.")
                clear_form()
                refresh()
            except Exception as exc:
                messagebox.showerror("Could not save student", str(exc))

        def delete_student():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Select a student", "Delete karne ke liye pehle row select karein.")
                return
            values = tree.item(selected[0], "values")
            if not messagebox.askyesno("Delete student", f"{values[2]} ({values[1]}) delete karein?\n\nIs student ki attendance bhi delete ho jayegi."):
                return
            try:
                query_db("DELETE FROM students WHERE student_id=%s", (values[0],))
                clear_form()
                refresh()
            except Exception as exc:
                messagebox.showerror("Could not delete student", str(exc))

        save_button.config(command=save_student)
        tk.Button(searchbar, text="Delete Selected", command=delete_student,
                  bg="#b42318", fg="white", relief="flat", padx=12, pady=6,
                  cursor="hand2").pack(side="right")
        search.bind("<KeyRelease>", refresh)
        tree.bind("<<TreeviewSelect>>", select_student)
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
        self.heading("Attendance Records", "Search and review saved attendance entries.")
        filters = tk.Frame(self.content, bg="#f7f9fc", padx=12, pady=10)
        filters.pack(fill="x", padx=20, pady=(4, 0))
        tk.Label(filters, text="Search", bg="#f7f9fc", fg=INK,
                 font=("Arial", 9, "bold")).pack(side="left", padx=(0, 8))
        search = tk.Entry(filters, width=35, relief="solid", bd=1)
        search.pack(side="left", ipady=4, padx=(0, 12))
        tk.Label(filters, text="Status", bg="#f7f9fc", fg=INK,
                 font=("Arial", 9, "bold")).pack(side="left", padx=(0, 6))
        status_filter = tk.StringVar(value="All")
        ttk.Combobox(filters, textvariable=status_filter,
                     values=["All", "Present", "Absent", "Leave"],
                     state="readonly", width=12).pack(side="left")
        tk.Label(filters, text="Roll, name, class, date or remarks",
                 bg="#f7f9fc", fg=MUTED).pack(side="left", padx=10)
        tree = self.make_table(("attendance_id", "roll_no", "name", "class_name",
                                "attendance_date", "status", "remarks"))
        tree.column("name", width=180)
        tree.column("remarks", width=220)

        def refresh(*_):
            try:
                tree.delete(*tree.get_children())
                term = search.get().strip()
                like = f"%{term}%"
                chosen_status = status_filter.get()
                rows = query_db("""
                    SELECT a.attendance_id, s.roll_no, s.name, s.class_name,
                           a.attendance_date, a.status, a.remarks
                    FROM attendance a JOIN students s ON s.student_id=a.student_id
                    WHERE (%s='' OR s.roll_no LIKE %s OR s.name LIKE %s
                           OR s.class_name LIKE %s OR CAST(a.attendance_date AS CHAR) LIKE %s
                           OR a.remarks LIKE %s)
                      AND (%s='All' OR a.status=%s)
                    ORDER BY a.attendance_date DESC, s.roll_no
                """, (term, like, like, like, like, like, chosen_status, chosen_status), True)
                for row in rows:
                    tree.insert("", "end", values=tuple(row[c] or "" for c in (
                        "attendance_id", "roll_no", "name", "class_name",
                        "attendance_date", "status", "remarks")))
            except Exception as exc:
                messagebox.showerror("Attendance search error", str(exc))

        search.bind("<KeyRelease>", refresh)
        status_filter.trace_add("write", refresh)
        refresh()

    def reports_page(self):
        self.heading("Reports & Analytics", "Student attendance percentages, status totals and downloadable reports.")
        actions = tk.Frame(self.content, bg="white")
        actions.pack(fill="x", padx=22, pady=12)
        tk.Button(actions, text="Export Excel / CSV Report", command=self.export,
                  bg=NAVY, fg="white", padx=14, pady=10,
                  relief="flat", cursor="hand2").pack(anchor="w", pady=7)
        tk.Button(actions, text="Create Attendance Chart", command=self.chart,
                  bg=BLUE, fg="white", padx=14, pady=10,
                  relief="flat", cursor="hand2").pack(anchor="w", pady=7)
        tk.Label(actions, text="Excel includes detailed attendance and a per-student summary. CSV contains the detailed records.",
                 bg="white", fg=MUTED, wraplength=720, justify="left").pack(anchor="w", pady=(4, 0))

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
            messagebox.showinfo("Report ready", f"Excel (detail + summary) aur CSV reports folder mein save ho gayi.\n\n{path}")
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
