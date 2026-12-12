from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from core.models import (
    Department, Role, Subject, ChecklistItem, FileType,
    FileSubmission, VerifyStatus, FeedbackSession, Complaint, LoginRequest
)
from django.utils import timezone

User = get_user_model()

class Command(BaseCommand):
    help = "Seed departments, subjects, all 17 faculty/staff members, and sample AQM submissions."

    def handle(self, *args, **kwargs):
        self.stdout.write("Seeding campus data...")

        # 1. Departments
        dept_cse, _ = Department.objects.get_or_create(
            code="CSE", defaults={"name": "Computer Science & Engineering"}
        )
        dept_entc, _ = Department.objects.get_or_create(
            code="ENTC", defaults={"name": "Electronics & Telecommunication"}
        )
        dept_civil, _ = Department.objects.get_or_create(
            code="CIVIL", defaults={"name": "Civil Engineering"}
        )
        dept_mech, _ = Department.objects.get_or_create(
            code="MECH", defaults={"name": "Mechanical Engineering"}
        )

        # 2. Admin User
        admin_user, created = User.objects.get_or_create(
            username="admin",
            defaults={
                "email": "admin@vvpengineering.org",
                "first_name": "System",
                "last_name": "Admin",
                "role": Role.ADMIN,
                "is_staff": True,
                "is_superuser": True,
                "designation": "System Administrator",
                "employee_id": "VVP-ADM-001"
            }
        )
        admin_user.set_password("Admin@123")
        admin_user.save()

        # 3. Principal
        prin, _ = User.objects.get_or_create(
            username="principal",
            defaults={
                "email": "principal@vvpengineering.org",
                "first_name": "Dr.",
                "last_name": "Principal",
                "role": Role.PRINCIPAL,
                "designation": "Principal & Director",
                "qualification": "Ph.D., M.E.",
                "employee_id": "VVP-PRIN-001"
            }
        )
        prin.set_password("Campus@123")
        prin.save()

        # 4. AQM Dean
        dean, _ = User.objects.get_or_create(
            username="aqm_dean",
            defaults={
                "email": "dean.aqm@vvpengineering.org",
                "first_name": "Prof.",
                "last_name": "Dean AQM",
                "role": Role.AQM_DEAN,
                "designation": "Dean (Academic Quality Monitoring)",
                "qualification": "Ph.D., M.Tech.",
                "employee_id": "VVP-AQM-001"
            }
        )
        dean.set_password("Campus@123")
        dean.save()

        # 5. All 17 Staff Members from Images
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
                "role": Role.AQM_MEMBER,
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
                    "must_change_password": False,
                    "is_active": True
                }
            )
            # Update fields in case user already existed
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

        # 7. Sample Checklist Submissions for Prof. Katkar
        dbms_subj = created_subjects[0]
        katkar = created_users["katkar.md"]
        academic_items = list(ChecklistItem.objects.filter(file_type=FileType.ACADEMIC).order_by("sr_no")[:8])

        sample_remarks = [
            ("Syllabus copy updated and verified with university circular.", VerifyStatus.VERIFIED),
            ("Course Outcomes mapped with POs/PSOs and Bloom's Taxonomy.", VerifyStatus.VERIFIED),
            ("Teaching plan formulated for 45 lecture hours with references.", VerifyStatus.VERIFIED),
            ("CO-PO mapping matrix ready with direct & indirect weightage.", VerifyStatus.PENDING),
            ("Academic calendar integrated with department milestones.", VerifyStatus.PENDING),
            ("Continuous assessment Rubrics draft uploaded for review.", VerifyStatus.PENDING),
            ("Laboratory assignment manual prepared with 10 practicals.", VerifyStatus.REJECTED),
            ("Previous university examination question paper analysis attached.", VerifyStatus.PENDING),
        ]

        for idx, item in enumerate(academic_items):
            rem, v_stat = sample_remarks[idx]
            FileSubmission.objects.update_or_create(
                faculty=katkar,
                subject=dbms_subj,
                item=item,
                academic_year="2026-27",
                semester="I",
                defaults={
                    "available": True,
                    "remark": rem,
                    "verify_status": v_stat,
                    "verified_by": dean if v_stat == VerifyStatus.VERIFIED else None,
                    "verified_at": timezone.now() if v_stat == VerifyStatus.VERIFIED else None,
                    "verification_remark": "Approved. Well documented." if v_stat == VerifyStatus.VERIFIED else (
                        "Please update assignment rubric criteria." if v_stat == VerifyStatus.REJECTED else ""
                    )
                }
            )

        # Sample personal file submission
        personal_items = list(ChecklistItem.objects.filter(file_type=FileType.PERSONAL).order_by("sr_no")[:4])
        for idx, item in enumerate(personal_items):
            FileSubmission.objects.update_or_create(
                faculty=katkar,
                subject=None,
                item=item,
                academic_year="2026-27",
                semester="I",
                defaults={
                    "available": True,
                    "remark": f"Personal file proof #{item.sr_no} updated.",
                    "verify_status": VerifyStatus.VERIFIED if idx < 2 else VerifyStatus.PENDING,
                    "verified_by": dean if idx < 2 else None,
                    "verified_at": timezone.now() if idx < 2 else None
                }
            )

        # 8. Sample Feedback Session
        fb, _ = FeedbackSession.objects.get_or_create(
            title="Mid-Term Student Feedback 2026-27",
            subject=dbms_subj,
            defaults={"created_by": dean, "is_active": True}
        )

        # 9. Sample Student Complaint
        Complaint.objects.get_or_create(
            subject="Project Lab AC and Projector maintenance",
            department=dept_cse,
            defaults={
                "description": "The overhead projector in Lab 3 flickers during seminar presentations.",
                "student_name": "Rohit Patil (TE CSE)",
                "status": Complaint.Status.OPEN
            }
        )

        # 10. Sample Login / Account Access Requests
        login_requests = [
            {
                "full_name": "Dr. Vikas Patil",
                "email": "patil.vikas@vvpengineering.org",
                "department": dept_cse,
                "designation": "Adjunct Professor",
                "reason": "Joining CSE Department for Cloud Architecture & Distributed Systems. Need faculty portal login access.",
                "status": LoginRequest.Status.PENDING
            },
            {
                "full_name": "Prof. Sneha Kulkarni",
                "email": "kulkarni.sneha@vvpengineering.org",
                "department": dept_cse,
                "designation": "Assistant Professor",
                "reason": "Appointed for SE CSE Data Structures practicals. Requesting AQM credentials.",
                "status": LoginRequest.Status.PENDING
            },
            {
                "full_name": "Prof. Rahul Mane",
                "email": "mane.rahul@vvpengineering.org",
                "department": dept_entc,
                "designation": "Assistant Professor",
                "reason": "Faculty login request for academic audit submissions.",
                "status": LoginRequest.Status.APPROVED
            }
        ]
        for lr in login_requests:
            LoginRequest.objects.get_or_create(
                email=lr["email"],
                defaults=lr
            )

        self.stdout.write(self.style.SUCCESS(
            f"Successfully seeded {len(staff_data)} staff members, {len(subjects)} subjects, and login requests."
        ))
