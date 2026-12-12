# V.V.P. Institute of Engineering & Technology, Solapur
## Academic Quality Monitoring (AQM) Android Application

> **Project Conceptualization & Development Team Credits:**  
> **Nikhil Karadkar, Gayatri Yedage, Shreya Aralimar, Sanskruti Guled, Sakshi Mense**

---

##  Project Directory Structure
All related project files are stored strictly inside `C:\Users\nikhi\Documents\AQM Application`, cleanly separated into two distinct folders by file type:

```
C:\Users\nikhi\Documents\AQM Application\
├── backend\                             # Python Django REST Framework Service
│   ├── aqm_backend\                     # Settings, WSGI, Root URLs
│   ├── core\                            # Core app: models, views, serializers, permissions
│   │   ├── management\commands\         # Seeding commands: seed_data.py
│   │   ├── migrations\                  # Database migrations (0001_initial.py)
│   │   ├── models.py                    # User, ChecklistItem, Submission, StudentComplaint, etc.
│   │   ├── serializers.py               # DRF Serializers with 14-digit PRN validation
│   │   ├── views.py                     # ViewSets, permissions, and business logic
│   │   └── permissions.py               # AQM Dean & Principal hierarchical permissions
│   ├── media\staff\                     # Uploaded official staff profile portraits
│   ├── db.sqlite3                       # Seeded SQLite database with 19 accounts & 21 checklist items
│   ├── manage.py                        # Django management script
│   ├── requirements.txt                 # Dependencies
│   └── test_suite.py                    # 15-point automated integration test suite
│
├── frontend\                            # Android Mobile Application Frontend
│   ├── index.html                       # Android shell, Welcome view, Role selector, Modals
│   ├── css\
│   │   └── style.css                    # Material 3 Android mobile UI styling (status bar, cards, badges)
│   ├── js\
│   │   └── app.js                       # Android app engine (dynamic role tabs, API bindings)
│   └── assets\
│       ├── images\campus_bg.jpg         # College building facade (from uploaded image)
│       └── staff\                       # 17 official staff portraits (staff_1.jpg to staff_17.jpg)
└── README.md                            # Comprehensive system documentation
```

---

##  Institutional Hierarchy & Workflow Authorities

1. **AQM Dean (Highest Authority)**:
   - Supreme authority overseeing institutional compliance.
   - **Exclusive powers**:
     - Verify and approve/reject requested faculty accounts.
     - Generate new Faculty and HOD accounts (optional photo upload, no default stock photo forced).
     - **Edit** Faculty & HOD details (designation, department, qualifications, email, phone).
     - **Suspend / Reactivate** or **Delete** staff accounts.
     - Review all submitted checklist documents and make decisions (`Accept`, `Make Correction`, `Reject`).
     - Review and resolve all Student Complaints & Queries.
     - Review all Student Reports submitted by Faculty and HOD.

2. **Principal (Higher Authority than HOD)**:
   - Authority directly above HOD and below AQM Dean.
   - **Role**:
     - Verify documents submitted by HOD and Faculty (`Accept`, `Make Correction`, `Reject` with remarks).
     - Review direct Student Complaints & Queries.
     - Review Student Reports submitted by Faculty & HOD.
     - Access institutional quality compliance matrix.

3. **Head Of Department (HOD)**:
   - Responsible for department academic governance.
   - Submits 21-point checklist documents for assigned courses.
   - Submits **Student Grievances** to AQM Dean & Principal via **Student Reports** (attaching submitter profile).

4. **Faculty**:
   - Submits evidence documents for the official **21 Academic Particulars** under **My Checklist**.
   - Submits **Student Grievances** to AQM Dean & Principal via **Student Reports**.
   - Can submit and update custom profile photo (no default photo forced).

5. **Students (Direct Access Channel)**:
   - **NO Login ID or Password required**.
   - Must provide:
     - **14-digit numeric PRN Number** (strictly validated).
     - **Department** (Computer Science, ENTC, Civil, Mechanical).
     - **Year** (First Year, Second Year, Third Year, Final Year).
     - **Semester** (1 to 8).
     - Problem / Feedback category, subject, and description.
   - Submissions route directly to **AQM Dean & Principal** under **Students Complaints**.

---

##  The 21 Academic Particulars (From Official Index)

The **My Checklist** view for Faculty and HOD strictly follows the 21 points from the college manual:
1. Academic Calendar
2. Syllabus
3. Time Table
4. Academic Diary
5. Lecture Engagement Register
6. University Question Papers
7. Books Refered
8. Question Bank (Theory)
9. Question Bank (Objective)
10. Attendance Record
11. Continuous Assessment Record
12. Unit Test : Question Paper, Result
13. Lab Manual
14. Assignments/Tutorial
15. Subject Notes in OBE Format
16. Presentations (PPTs)
17. Additional Topics covered (other than syllabus)
18. Model Answer Sheets
19. Expert Lectures Records
20. Industrial or Site Visit Records
21. Visual Aids

---

##  Login Credentials for Quick Testing

All seeded accounts use password: `Campus@123`

| Role | Username / Login ID | Full Name | Designation |
| :--- | :--- | :--- | :--- |
| **AQM Dean** | `dean.aqm` | Dr. Dean AQM | Dean (Academic Quality Monitoring) |
| **Principal** | `principal` | Dr. S.V. Kulkarni | Principal & Director |
| **HOD (CSE)** | `deshmukh.pr` | Dr. P.R. Deshmukh | H.O.D. & Professor |
| **Faculty (CSE)** | `katkar.md` | Prof. M.D. Katkar | Assistant Professor |
| **Faculty (CSE)** | `kumbhar.nr` | Prof. N.R. Kumbhar | Assistant Professor |
| **Faculty (CSE)** | `shinde.rj` | Prof. R.J. Shinde | Assistant Professor |
| **Faculty (CSE)** | `patil.sm` | Prof. S.M. Patil | Assistant Professor |
| **Student** | *(No Login)* | Fill 14-digit PRN | Public Direct Query Submission |

---

##  Running the Application

### 1. Backend Server (Django REST API)
```powershell
cd "C:\Users\nikhi\Documents\AQM Application\backend"
py -3.14 manage.py runserver 127.0.0.1:8000
```
- API Base: `http://127.0.0.1:8000/api/`
- Media Base: `http://127.0.0.1:8000/media/`
- Django Admin: `http://127.0.0.1:8000/django-admin/`

### 2. Frontend Application (Android Mobile Interface)
Open in browser or serve via lightweight local HTTP server:
```powershell
cd "C:\Users\nikhi\Documents\AQM Application\frontend"
py -3.14 -m http.server 5500 --bind 127.0.0.1
```
Open **`http://127.0.0.1:5500`** in Google Chrome or any mobile browser. (Press `F12` -> toggle device toolbar `Ctrl+Shift+M` to view as Pixel / Galaxy Android device).

### 3. Run Automated 15-Point Test Suite
```powershell
cd "C:\Users\nikhi\Documents\AQM Application\backend"
py -3.14 test_suite.py
```
Outputs `ALL 15 INTEGRATION TESTS PASSED 100%!`.
