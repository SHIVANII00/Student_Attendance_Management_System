STUDENT ATTENDANCE MANAGEMENT SYSTEM
Python + Tkinter + MySQL + Pandas + NumPy + Matplotlib + Seaborn

FEATURES
1. Dashboard: total students and today's attendance summary.
2. Student Management: add and view student records.
3. Mark Attendance: Present, Absent or Leave; date and remarks.
4. Attendance Records: view saved attendance entries.
5. Reports: attendance percentage for each student.
6. Export: Excel and CSV reports.
7. Analytics: attendance summary chart.

SETUP
1. Python aur MySQL Server install hona chahiye.
2. MySQL Server ko start karein.
3. Is folder ko VS Code mein open karein.
4. config.py open karke YOUR_MYSQL_PASSWORD ki jagah apna MySQL root password likhein.
5. VS Code terminal open karke run karein:
   py -m pip install -r requirements.txt
6. Phir run karein:
   py main.py

DATABASE
Application pehli baar start hone par attendance_management database aur required tables khud create karegi.
MySQL user ko database create karne ki permission honi chahiye.

USE
1. Add / View Students mein Roll No, Student Name aur Class bharke Add Student click karein.
2. Mark Attendance mein student select karein, date check karein aur Present/Absent/Leave select karein.
3. Save Attendance click karein.
4. Attendance Records mein saved entries dekhein.
5. Reports & Analytics mein attendance percentage aur Excel/CSV export dekhein.

IMPORTANT
- Har student ka Roll No unique hona chahiye.
- Ek student ki ek date ki attendance dobara save karne par purana status update hota hai.
- Attendance percentage = Present days / Total marked days x 100.
- Leave ko total marked days mein include kiya gaya hai; college ke rules ke mutabik calculation badli ja sakti hai.
- MySQL password kisi ke saath share na karein.
