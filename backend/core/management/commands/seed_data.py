from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from core.models import (
    Department, Role, Subject, ChecklistItem, FileType,
    FileSubmission, VerifyStatus, StudentComplaint, FacultyStudentReport, LoginRequest
)
from core.constants import ACADEMIC_FILE_ITEMS, PERSONAL_FILE_ITEMS

User = get_user_model()


class Command(BaseCommand):
    help = "Seed database with college hierarchy, checklist items, staff profiles, and student reports."

    def handle(self, *args, **kwargs):
        self.stdout.write("Initializing database seeding for AQM Application...")

        # 1. Load 21 Academic Particulars + 10 Personal items
        for file_type, items in (
            (FileType.ACADEMIC, ACADEMIC_FILE_ITEMS),
            (FileType.PERSONAL, PERSONAL_FILE_ITEMS),
        ):
            for i, title in enumerate(items, start=1):
                ChecklistItem.objects.update_or_create(
                    file_type=file_type, sr_no=i, defaults={"title": title}
                )
        self.stdout.write(self.style.SUCCESS("Checklist items loaded (21 Academic + 10 Personal)."))

        # 2. Departments
        dept_cse, _ = Department.objects.get_or_create(code="CSE", defaults={"name": "Computer Science & Engineering"})
        dept_entc, _ = Department.objects.get_or_create(code="ENTC", defaults={"name": "Electronics & Telecommunication"})
        dept_civil, _ = Department.objects.get_or_create(code="CIVIL", defaults={"name": "Civil Engineering"})
        dept_mech, _ = Department.objects.get_or_create(code="MECH", defaults={"name": "Mechanical Engineering"})

        # 3. AQM Dean (Highest Authority in college)
        dean, _ = User.objects.get_or_create(
            username="dean.aqm",
            defaults={
                "first_name": "Prof. Dr.",
                "last_name": "Dean AQM",
                "email": "dean.aqm@vvpengineering.org",
                "role": Role.AQM_DEAN,
                "designation": "Dean (Academic Quality Monitoring) & Top Authority",
                "qualification": "Ph.D., M.Tech.",
                "department": dept_cse,
                "employee_id": "VVP-AQM-001",
                "is_staff": True,
                "is_superuser": True
            }
        )
        dean.role = Role.AQM_DEAN
        dean.is_superuser = True
        dean.is_staff = True
        dean.set_password("Campus@123")
        dean.save()

        # 4. Principal (Higher Authority than HOD)
        principal, _ = User.objects.get_or_create(
            username="principal",
            defaults={
                "first_name": "Dr.",
                "last_name": "Principal Director",
                "email": "principal@vvpengineering.org",
                "role": Role.PRINCIPAL,
                "designation": "Principal & Director",
                "qualification": "Ph.D., M.E. (Mechanical)",
                "employee_id": "VVP-PRIN-001",
                "is_staff": True
            }
        )
        principal.role = Role.PRINCIPAL
        principal.is_staff = True
        principal.set_password("Campus@123")
        principal.save()

        # 5. 17 Staff Members (from official institution documents)
        staff_data = [
            {
                "sr": 1,
                "username": "deshmukh.pr",
                "first_name": "Dr. P.R.",
                "last_name": "Deshmukh",
                "email": "deshmukh.pr@vvpengineering.org",
                "qualification": "PhD",
                "designation": "H.O.D. & Professor",
                "role": Role.HOD,
                "dept": dept_cse,
                "employee_id": "VVP-CSE-001",
                "phone": "+91 98220 12301",
                "photo": "assets/staff/staff_1.jpg"
            },
            {
                "sr": 2,
                "username": "katkar.md",
                "first_name": "M.D.",
                "last_name": "Katkar",
                "email": "katkar.md@vvpengineering.org",
                "qualification": "M.Tech(CSE), PhD Pursuing",
                "designation": "Assistant Professor",
                "role": Role.FACULTY,
                "dept": dept_cse,
                "employee_id": "VVP-CSE-002",
                "phone": "+91 98220 12302",
                "photo": "assets/staff/staff_2.jpg"
            },
            {
                "sr": 3,
                "username": "goden.na",
                "first_name": "N.A.",
                "last_name": "Goden",
                "email": "goden.na@vvpengineering.org",
                "qualification": "M.Tech(CSE), PhD Pursuing",
                "designation": "Assistant Professor & PG Coordinator",
                "role": Role.FACULTY,
                "dept": dept_cse,
                "employee_id": "VVP-CSE-003",
                "phone": "+91 98220 12303",
                "photo": "assets/staff/staff_3.jpg"
            },
            {
                "sr": 4,
                "username": "nandi.sa",
                "first_name": "S.A.",
                "last_name": "Nandi",
                "email": "nandi.sa@vvpengineering.org",
                "qualification": "M.Tech.(CSE), PhD Pursuing",
                "designation": "Assistant Professor",
                "role": Role.FACULTY,
                "dept": dept_cse,
                "employee_id": "VVP-CSE-004",
                "phone": "+91 98220 12304",
                "photo": "assets/staff/staff_4.jpg"
            },
            {
                "sr": 5,
                "username": "pawar.ja",
                "first_name": "J.A.",
                "last_name": "Pawar",
                "email": "pawar.ja@vvpengineering.org",
                "qualification": "M.Tech.(CSE)",
                "designation": "Assistant Professor",
                "role": Role.FACULTY,
                "dept": dept_cse,
                "employee_id": "VVP-CSE-005",
                "phone": "+91 98220 12305",
                "photo": "assets/staff/staff_5.jpg"
            },
            {
                "sr": 6,
                "username": "shendage.sn",
                "first_name": "S.N.",
                "last_name": "Shendage",
                "email": "shendage.sn@vvpengineering.org",
                "qualification": "M.E.(SE)",
                "designation": "Assistant Professor",
                "role": Role.FACULTY,
                "dept": dept_cse,
                "employee_id": "VVP-CSE-006",
                "phone": "+91 98220 12306",
                "photo": "assets/staff/staff_6.jpg"
            },
            {
                "sr": 7,
                "username": "bachute.us",
                "first_name": "U.S.",
                "last_name": "Bachute",
                "email": "bachute.us@vvpengineering.org",
                "qualification": "M.Tech.(IT-Networking)",
                "designation": "Assistant Professor",
                "role": Role.FACULTY,
                "dept": dept_cse,
                "employee_id": "VVP-CSE-007",
                "phone": "+91 98220 12307",
                "photo": "assets/staff/staff_7.jpg"
            },
            {
                "sr": 8,
                "username": "kurapati.i",
                "first_name": "I.",
                "last_name": "Kurapati",
                "email": "kurapati.i@vvpengineering.org",
                "qualification": "M.Tech.(CSE)",
                "designation": "Assistant Professor",
                "role": Role.FACULTY,
                "dept": dept_cse,
                "employee_id": "VVP-CSE-008",
                "phone": "+91 98220 12308",
                "photo": "assets/staff/staff_8.jpg"
            },
            {
                "sr": 9,
                "username": "halke.ad",
                "first_name": "A.D.",
                "last_name": "Halke",
                "email": "halke.ad@vvpengineering.org",
                "qualification": "M.Tech.(Digital Systems)",
                "designation": "Assistant Professor",
                "role": Role.FACULTY,
                "dept": dept_cse,
                "employee_id": "VVP-CSE-009",
                "phone": "+91 98220 12309",
                "photo": "assets/staff/staff_9.jpg"
            },
            {
                "sr": 10,
                "username": "ghante.sa",
                "first_name": "S.A.",
                "last_name": "Ghante",
                "email": "ghante.sa@vvpengineering.org",
                "qualification": "M.Tech.(CSE)",
                "designation": "Assistant Professor",
                "role": Role.FACULTY,
                "dept": dept_cse,
                "employee_id": "VVP-CSE-010",
                "phone": "+91 98220 12310",
                "photo": "assets/staff/staff_10.jpg"
            },
            {
                "sr": 11,
                "username": "mangalaram.ka",
                "first_name": "K.A.",
                "last_name": "Mangalaram",
                "email": "mangalaram.ka@vvpengineering.org",
                "qualification": "M.Tech.(CSE)",
                "designation": "Assistant Professor",
                "role": Role.FACULTY,
                "dept": dept_cse,
                "employee_id": "VVP-CSE-011",
                "phone": "+91 98220 12311",
                "photo": "assets/staff/staff_11.jpg"
            },
            {
                "sr": 12,
                "username": "inamdar.sj",
                "first_name": "S.J.",
                "last_name": "Inamdar",
                "email": "inamdar.sj@vvpengineering.org",
                "qualification": "M.Tech.(CSE)",
                "designation": "Assistant Professor",
                "role": Role.FACULTY,
                "dept": dept_cse,
                "employee_id": "VVP-CSE-012",
                "phone": "+91 98220 12312",
                "photo": "assets/staff/staff_12.jpg"
            },
            {
                "sr": 13,
                "username": "bhorkar.ms",
                "first_name": "M.S.",
                "last_name": "Bhorkar",
                "email": "bhorkar.ms@vvpengineering.org",
                "qualification": "M.Tech.(CSE)",
                "designation": "Assistant Professor",
                "role": Role.FACULTY,
                "dept": dept_cse,
                "employee_id": "VVP-CSE-013",
                "phone": "+91 98220 12313",
                "photo": "assets/staff/staff_13.jpg"
            },
            {
                "sr": 14,
                "username": "dange.dl",
                "first_name": "D.L.",
                "last_name": "Dange",
                "email": "dange.dl@vvpengineering.org",
                "qualification": "M.Tech (CSE)*",
                "designation": "Assistant Professor",
                "role": Role.FACULTY,
                "dept": dept_cse,
                "employee_id": "VVP-CSE-014",
                "phone": "+91 98220 12314",
                "photo": "assets/staff/staff_14.jpg"
            },
            {
                "sr": 15,
                "username": "gavasane.ab",
                "first_name": "A.B.",
                "last_name": "Gavasane",
                "email": "gavasane.ab@vvpengineering.org",
                "qualification": "M.Tech (CSE)*",
                "designation": "Assistant Professor",
                "role": Role.FACULTY,
                "dept": dept_cse,
                "employee_id": "VVP-CSE-015",
                "phone": "+91 98220 12315",
                "photo": "assets/staff/staff_15.jpg"
            },
            {
                "sr": 16,
                "username": "nadaf.sa",
                "first_name": "S.A.",
                "last_name": "Nadaf",
                "email": "nadaf.sa@vvpengineering.org",
                "qualification": "M.Tech. (ENTC) *",
                "designation": "Assistant Professor",
                "role": Role.FACULTY,
                "dept": dept_entc,
                "employee_id": "VVP-ENTC-016",
                "phone": "+91 98220 12316",
                "photo": "assets/staff/staff_16.jpg"
            },
            {
                "sr": 17,
                "username": "randive.mn",
                "first_name": "M.N.",
                "last_name": "Randive",
                "email": "randive.mn@vvpengineering.org",
                "qualification": "M.Tech. (EN & TC)*",
                "experience": "2 Years",
                "designation": "Lab Assistant",
                "role": Role.FACULTY,
                "dept": dept_cse,
                "employee_id": "VVP-CSE-017",
                "phone": "+91 98220 12317",
                "photo": "assets/staff/staff_17.jpg"
            }
        ]

        created_users = {}
        for item in staff_data:
            u, _ = User.objects.get_or_create(
                username=item["username"],
                defaults={
                    "first_name": item["first_name"],
                    "last_name": item["last_name"],
                    "email": item["email"],
                    "role": item["role"],
                    "department": item["dept"],
                    "designation": item["designation"],
                    "qualification": item["qualification"],
                    "experience": item.get("experience", ""),
                    "employee_id": item["employee_id"],
                    "phone": item["phone"],
                    "photo": item["photo"],
                    "is_active": True
                }
            )
            u.first_name = item["first_name"]
            u.last_name = item["last_name"]
            u.email = item["email"]
            u.role = item["role"]
            u.department = item["dept"]
            u.designation = item["designation"]
            u.qualification = item["qualification"]
            u.experience = item.get("experience", "")
            u.employee_id = item["employee_id"]
            u.phone = item["phone"]
            u.photo = item["photo"]
            u.set_password("Campus@123")
            u.save()
            created_users[item["username"]] = u

        # 6. Subjects
        subjects = [
            ("Database Management Systems", "TE CSE", dept_cse, created_users["katkar.md"]),
            ("Computer Networks & Security", "TE CSE", dept_cse, created_users["goden.na"]),
            ("Operating Systems", "SE CSE", dept_cse, created_users["nandi.sa"]),
            ("Software Engineering", "SE CSE", dept_cse, created_users["shendage.sn"]),
            ("Data Structures & Algorithms", "SE CSE", dept_cse, created_users["pawar.ja"]),
            ("Cloud Computing & DevOps", "BE CSE", dept_cse, created_users["bachute.us"]),
            ("Machine Learning & AI", "BE CSE", dept_cse, created_users["kurapati.i"]),
            ("Digital Signal Processing", "TE ENTC", dept_entc, created_users["nadaf.sa"]),
        ]

        created_subjects = []
        for name, class_name, dept, incharge in subjects:
            subj, _ = Subject.objects.get_or_create(
                name=name, class_name=class_name, department=dept,
                defaults={"incharge": incharge, "academic_year": "2026-27", "semester": "I"}
            )
            subj.incharge = incharge
            subj.save()
            created_subjects.append(subj)

        # 7. Sample Submissions for Prof. Katkar across 21 Academic Particulars
        dbms_subj = created_subjects[0]
        katkar = created_users["katkar.md"]
        academic_items = list(ChecklistItem.objects.filter(file_type=FileType.ACADEMIC).order_by("sr_no"))

        sample_submissions = [
            (1, "Academic calendar 2026-27 attached with college milestones.", VerifyStatus.VERIFIED, "Verified and in line with university dates."),
            (2, "University syllabus copy verified for Solapur University.", VerifyStatus.VERIFIED, "Accepted."),
            (3, "Class timetable approved by HOD attached.", VerifyStatus.VERIFIED, "Verified."),
            (4, "Academic teacher diary entries completed up to Unit 3.", VerifyStatus.CORRECTION, "Please complete signatures for week 4."),
            (5, "Daily lecture engagement register attached.", VerifyStatus.PENDING, ""),
            (6, "Previous 3 years university question papers uploaded.", VerifyStatus.PENDING, ""),
            (7, "List of standard reference textbooks compiled.", VerifyStatus.VERIFIED, "Accepted."),
            (8, "Theory question bank for Units 1-4 ready.", VerifyStatus.PENDING, ""),
            (9, "Objective multiple choice question bank attached.", VerifyStatus.PENDING, ""),
            (10, "Student attendance register up to date.", VerifyStatus.REJECTED, "Attendance percentage must be recalculated."),
            (11, "Continuous assessment rubrics matrix draft uploaded.", VerifyStatus.PENDING, ""),
            (12, "Unit test 1 question paper and model answers uploaded.", VerifyStatus.PENDING, ""),
            (13, "Lab manual for 10 DBMS practicals attached.", VerifyStatus.VERIFIED, "Accepted.")
        ]

        for sr, remark, v_stat, v_rem in sample_submissions:
            if sr <= len(academic_items):
                item = academic_items[sr - 1]
                FileSubmission.objects.update_or_create(
                    faculty=katkar,
                    subject=dbms_subj,
                    item=item,
                    academic_year="2026-27",
                    semester="I",
                    defaults={
                        "available": True,
                        "remark": remark,
                        "verify_status": v_stat,
                        "verified_by": dean if v_stat in (VerifyStatus.VERIFIED, VerifyStatus.CORRECTION) else None,
                        "verified_at": timezone.now() if v_stat != VerifyStatus.PENDING else None,
                        "verification_remark": v_rem
                    }
                )

        # 8. Student Complaints (Direct by Student with 14-digit PRN)
        StudentComplaint.objects.get_or_create(
            prn_number="20240123456789",
            subject="Project Lab AC & High-End PC Access",
            defaults={
                "student_name": "Aditya Shinde",
                "department": dept_cse,
                "year": StudentComplaint.YearChoices.THIRD_YEAR,
                "semester": 5,
                "category": "Laboratory",
                "description": "Lab 3 projector resolution is low during seminar presentations, and extra GPU access needed for Deep Learning project.",
                "status": StudentComplaint.Status.OPEN
            }
        )
        StudentComplaint.objects.get_or_create(
            prn_number="20250987654321",
            subject="Digital Library Reference Book Accessibility",
            defaults={
                "student_name": "Snehal Jadhav",
                "department": dept_cse,
                "year": StudentComplaint.YearChoices.SECOND_YEAR,
                "semester": 3,
                "category": "Academic",
                "description": "Requesting additional copies of Korth DBMS 7th Edition in departmental library.",
                "status": StudentComplaint.Status.IN_REVIEW,
                "resolution_note": "Principal has ordered 10 new copies through college bookstore."
            }
        )

        # 9. Faculty / HOD Student Reports (Submitted by Faculty/HOD to AQM Dean & Principal)
        FacultyStudentReport.objects.get_or_create(
            title="Attendance Shortage Alert - TE CSE Batch B",
            defaults={
                "submitted_by": created_users["deshmukh.pr"],  # Submitted by HOD
                "student_name": "Batch B (Selected 4 Students)",
                "prn_number": "20240123456711",
                "department": dept_cse,
                "class_year": "Third Year (TE CSE)",
                "description": "Four students have attendance below 65% in DBMS practicals. Letters sent to parents; requesting Dean's counseling intervention.",
                "status": FacultyStudentReport.Status.PENDING,
                "action_taken": ""
            }
        )
        FacultyStudentReport.objects.get_or_create(
            title="Classroom Acoustic & Audio Mic Maintenance",
            defaults={
                "submitted_by": created_users["katkar.md"],  # Submitted by Faculty
                "student_name": "SE CSE Class Representative",
                "prn_number": "20250987654300",
                "department": dept_cse,
                "class_year": "Second Year (SE CSE)",
                "description": "Students in Room 204 reported audio echo issues during lectures. HOD informed; forwarded for Principal approval.",
                "status": FacultyStudentReport.Status.REVIEWED,
                "action_taken": "Audio system technician scheduled for Saturday inspection.",
                "reviewed_by": dean,
                "reviewed_at": timezone.now()
            }
        )

        # 10. Login Requests (Submitted from login page with optional photo)
        LoginRequest.objects.get_or_create(
            email="patil.vikas@vvpengineering.org",
            defaults={
                "full_name": "Dr. Vikas Patil",
                "department": dept_cse,
                "designation": "Adjunct Professor",
                "qualification": "Ph.D. in Computer Engineering",
                "reason": "Joining CSE Department for Cloud Architecture & Distributed Systems. Need faculty portal login access.",
                "status": LoginRequest.Status.PENDING
            }
        )
        LoginRequest.objects.get_or_create(
            email="kulkarni.sneha@vvpengineering.org",
            defaults={
                "full_name": "Prof. Sneha Kulkarni",
                "department": dept_cse,
                "designation": "Assistant Professor",
                "qualification": "M.Tech (CSE)",
                "reason": "Appointed for SE CSE Data Structures practicals. Requesting AQM credentials.",
                "status": LoginRequest.Status.PENDING
            }
        )

        self.stdout.write(self.style.SUCCESS(
            "Successfully seeded AQM Application: AQM Dean, Principal, HOD, 17 Faculty members, 21 Checklist items, and Student Complaints."
        ))
