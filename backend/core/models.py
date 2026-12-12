import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models

CURRENT_YEAR = "2026-27"


class Role(models.TextChoices):
    AQM_DEAN = "AQM_DEAN", "AQM Dean"
    PRINCIPAL = "PRINCIPAL", "Principal"
    HOD = "HOD", "Head Of Department"
    FACULTY = "FACULTY", "Faculty"


DEAN_AND_PRINCIPAL = (Role.AQM_DEAN, Role.PRINCIPAL)


class Department(models.Model):
    name = models.CharField(max_length=120, unique=True)
    code = models.CharField(max_length=10, unique=True)

    def __str__(self):
        return self.name


class User(AbstractUser):
    """username == the generated Login ID or custom ID."""

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.FACULTY)
    department = models.ForeignKey(
        Department, null=True, blank=True, on_delete=models.SET_NULL, related_name="users"
    )
    phone = models.CharField(max_length=15, blank=True)
    employee_id = models.CharField(max_length=30, blank=True)
    designation = models.CharField(max_length=80, blank=True)
    qualification = models.CharField(max_length=120, blank=True)
    experience = models.CharField(max_length=50, blank=True)
    photo = models.CharField(max_length=255, blank=True)
    must_change_password = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        if self.is_superuser and not self.role:
            self.role = Role.AQM_DEAN
        super().save(*args, **kwargs)

    @property
    def full_name(self):
        return self.get_full_name() or self.username


class Subject(models.Model):
    name = models.CharField(max_length=150)
    class_name = models.CharField(max_length=50)  # e.g. "TE CSE"
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name="subjects")
    incharge = models.ForeignKey(
        User, null=True, blank=True, on_delete=models.SET_NULL, related_name="subjects"
    )
    academic_year = models.CharField(max_length=9, default=CURRENT_YEAR)
    semester = models.CharField(max_length=10, default="I")

    def __str__(self):
        return f"{self.name} ({self.class_name})"


class FileType(models.TextChoices):
    ACADEMIC = "ACADEMIC", "Academic File"
    PERSONAL = "PERSONAL", "Personal File"


class ChecklistItem(models.Model):
    file_type = models.CharField(max_length=10, choices=FileType.choices)
    sr_no = models.PositiveSmallIntegerField()
    title = models.CharField(max_length=200)

    class Meta:
        unique_together = ("file_type", "sr_no")
        ordering = ["file_type", "sr_no"]

    def __str__(self):
        return f"{self.file_type} #{self.sr_no} {self.title}"


class VerifyStatus(models.TextChoices):
    PENDING = "PENDING", "Pending"
    VERIFIED = "VERIFIED", "Accepted"
    CORRECTION = "CORRECTION", "Make Correction"
    REJECTED = "REJECTED", "Rejected"


class FileSubmission(models.Model):
    """Faculty ticks 'Completed/Available (Yes/No)', adds a remark and uploads proof."""

    faculty = models.ForeignKey(User, on_delete=models.CASCADE, related_name="submissions")
    subject = models.ForeignKey(
        Subject, null=True, blank=True, on_delete=models.CASCADE, related_name="submissions"
    )  # null for Personal File items
    item = models.ForeignKey(ChecklistItem, on_delete=models.PROTECT, related_name="submissions")
    academic_year = models.CharField(max_length=9, default=CURRENT_YEAR)
    semester = models.CharField(max_length=10, default="I")
    available = models.BooleanField(default=False)  # Yes / No
    remark = models.CharField(max_length=300, blank=True)
    attachment = models.FileField(upload_to="submissions/%Y/%m/", null=True, blank=True)
    submitted_at = models.DateTimeField(auto_now=True)

    verify_status = models.CharField(
        max_length=12, choices=VerifyStatus.choices, default=VerifyStatus.PENDING
    )
    verified_by = models.ForeignKey(
        User, null=True, blank=True, on_delete=models.SET_NULL, related_name="verified_submissions"
    )
    verified_at = models.DateTimeField(null=True, blank=True)
    verification_remark = models.CharField(max_length=300, blank=True)

    class Meta:
        ordering = ["-submitted_at"]


class DepartmentFile(models.Model):
    """HOD uploads department level files; AQM Dean & Principal verify."""

    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name="files")
    title = models.CharField(max_length=200)
    academic_year = models.CharField(max_length=9, default=CURRENT_YEAR)
    semester = models.CharField(max_length=10, default="I")
    attachment = models.FileField(upload_to="department_files/%Y/%m/")
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name="department_uploads")
    uploaded_at = models.DateTimeField(auto_now_add=True)
    verify_status = models.CharField(
        max_length=12, choices=VerifyStatus.choices, default=VerifyStatus.PENDING
    )
    verified_by = models.ForeignKey(
        User, null=True, blank=True, on_delete=models.SET_NULL, related_name="verified_department_files"
    )
    verified_at = models.DateTimeField(null=True, blank=True)
    verification_remark = models.CharField(max_length=300, blank=True)

    class Meta:
        ordering = ["-uploaded_at"]


class StudentComplaint(models.Model):
    """Direct student queries / complaints / feedback submitted without ID/password."""

    class Status(models.TextChoices):
        OPEN = "OPEN", "Open"
        IN_REVIEW = "IN_REVIEW", "In Review"
        RESOLVED = "RESOLVED", "Resolved"

    class YearChoices(models.TextChoices):
        FIRST_YEAR = "First Year", "First Year"
        SECOND_YEAR = "Second Year", "Second Year"
        THIRD_YEAR = "Third Year", "Third Year"
        FINAL_YEAR = "Final Year", "Final Year"

    prn_number = models.CharField(max_length=14)  # 14 digits validated
    student_name = models.CharField(max_length=120, blank=True)
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name="student_complaints")
    year = models.CharField(max_length=20, choices=YearChoices.choices)
    semester = models.PositiveSmallIntegerField()  # 1 to 8
    category = models.CharField(max_length=50, default="Academic")
    subject = models.CharField(max_length=200)
    description = models.TextField()
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.OPEN)
    resolution_note = models.TextField(blank=True)
    reviewed_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"PRN: {self.prn_number} - {self.subject} ({self.status})"


class FacultyStudentReport(models.Model):
    """Student Grievance / Complaint submitted on behalf of students by Faculty or HOD to AQM Dean and Principal."""

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending Review"
        REVIEWED = "REVIEWED", "In Review"
        RESOLVED = "RESOLVED", "Resolved"

    submitted_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name="submitted_student_reports")
    student_name = models.CharField(max_length=120)
    prn_number = models.CharField(max_length=14, blank=True)
    department = models.ForeignKey(Department, on_delete=models.CASCADE)
    class_year = models.CharField(max_length=50)  # e.g. "Third Year (TE CSE)"
    title = models.CharField(max_length=200)
    description = models.TextField()
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.PENDING)
    action_taken = models.TextField(blank=True)
    reviewed_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    reviewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title} by {self.submitted_by.full_name}"


class LoginRequest(models.Model):
    """Account access requests submitted by new faculty/staff to AQM Dean."""

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"

    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    department = models.ForeignKey(Department, null=True, blank=True, on_delete=models.SET_NULL)
    designation = models.CharField(max_length=100, blank=True)
    qualification = models.CharField(max_length=120, blank=True)
    photo = models.CharField(max_length=255, blank=True)
    reason = models.TextField()
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.full_name} ({self.email}) - {self.status}"


class NameChangeRequest(models.Model):
    """Requests submitted by staff, faculty, or Principal to edit their name, pending AQM Dean approval."""

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="name_change_requests")
    current_first_name = models.CharField(max_length=150)
    current_last_name = models.CharField(max_length=150, blank=True)
    requested_first_name = models.CharField(max_length=150)
    requested_last_name = models.CharField(max_length=150, blank=True)
    reason = models.TextField(blank=True)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PENDING)
    decision_remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Name change for {self.user.username} -> {self.requested_first_name} {self.requested_last_name} ({self.status})"

