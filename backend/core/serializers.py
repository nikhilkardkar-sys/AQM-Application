import os
import secrets
from django.contrib.auth import get_user_model
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

BLOCKED_ATTACHMENT_EXTENSIONS = {
    ".exe", ".bat", ".cmd", ".sh", ".ps1", ".vbs", ".js", ".mjs",
    ".html", ".htm", ".svg", ".php", ".py", ".rb", ".msi", ".dll",
}
MAX_ATTACHMENT_BYTES = 10 * 1024 * 1024  # 10 MB

from .models import (
    CURRENT_YEAR, ChecklistItem, Department, DepartmentFile, FacultyStudentReport,
    FileSubmission, FileType, LoginRequest, NameChangeRequest, Role, StudentComplaint, Subject, VerifyStatus,
)

User = get_user_model()


# ---------- AUTH / USERS ----------
class UserSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source="department.name", read_only=True, default=None)

    class Meta:
        model = User
        fields = [
            "id", "username", "first_name", "last_name", "email", "phone", "role",
            "department", "department_name", "employee_id", "designation",
            "qualification", "experience", "photo",
            "must_change_password", "is_active"
        ]
        read_only_fields = ["id", "username", "department_name"]


class LoginSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        username_or_email = attrs.get(self.username_field, "").strip()
        if "@" in username_or_email:
            user = User.objects.filter(email__iexact=username_or_email).first()
            if user:
                attrs[self.username_field] = user.username
        data = super().validate(attrs)
        data["user"] = UserSerializer(self.user).data
        return data


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField()
    new_password = serializers.CharField(min_length=6)


class GenerateUserSerializer(serializers.Serializer):
    first_name = serializers.CharField()
    last_name = serializers.CharField(required=False, allow_blank=True, default="")
    role = serializers.ChoiceField(choices=Role.choices)
    department = serializers.PrimaryKeyRelatedField(
        queryset=Department.objects.all(), required=False, allow_null=True
    )
    email = serializers.EmailField(required=False, allow_blank=True, default="")
    phone = serializers.CharField(required=False, allow_blank=True, default="")
    employee_id = serializers.CharField(required=False, allow_blank=True, default="")
    designation = serializers.CharField(required=False, allow_blank=True, default="")
    qualification = serializers.CharField(required=False, allow_blank=True, default="")
    experience = serializers.CharField(required=False, allow_blank=True, default="")
    photo = serializers.CharField(required=False, allow_blank=True, default="")


class StaffUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "first_name", "last_name", "email", "phone", "role", "department",
            "designation", "qualification", "experience", "employee_id", "photo", "is_active"
        ]


# ---------- MASTER DATA ----------
class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = ["id", "name", "code"]


class SubjectSerializer(serializers.ModelSerializer):
    incharge_name = serializers.CharField(source="incharge.full_name", read_only=True)
    department_name = serializers.CharField(source="department.name", read_only=True)

    class Meta:
        model = Subject
        fields = [
            "id", "name", "class_name", "department", "department_name",
            "incharge", "incharge_name", "academic_year", "semester"
        ]


class ChecklistItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChecklistItem
        fields = ["id", "file_type", "sr_no", "title"]


# ---------- FILE SUBMISSIONS ----------
class FileSubmissionSerializer(serializers.ModelSerializer):
    item_title = serializers.CharField(source="item.title", read_only=True)
    item_file_type = serializers.CharField(source="item.file_type", read_only=True)
    faculty_name = serializers.CharField(source="faculty.full_name", read_only=True)
    subject_name = serializers.CharField(source="subject.name", read_only=True, default=None)
    verified_by_name = serializers.CharField(source="verified_by.full_name", read_only=True, default=None)

    class Meta:
        model = FileSubmission
        fields = [
            "id", "faculty", "faculty_name", "subject", "subject_name", "item",
            "item_title", "item_file_type", "academic_year", "semester", "available",
            "remark", "attachment", "submitted_at", "verify_status", "verified_by_name",
            "verified_at", "verification_remark"
        ]
        read_only_fields = ["id", "faculty", "submitted_at", "verify_status", "verified_at", "verification_remark"]

    def validate_attachment(self, file_obj):
        if file_obj:
            ext = os.path.splitext(file_obj.name)[1].lower()
            if ext in BLOCKED_ATTACHMENT_EXTENSIONS:
                raise serializers.ValidationError(f"File type '{ext}' is not allowed for security reasons.")
            if file_obj.size > MAX_ATTACHMENT_BYTES:
                raise serializers.ValidationError("Attachment size must be 10 MB or smaller.")
        return file_obj

    def validate(self, attrs):
        item = attrs.get("item") or getattr(self.instance, "item", None)
        if item and item.file_type == FileType.PERSONAL:
            attrs["subject"] = None
        return attrs

    def create(self, validated):
        user = self.context["request"].user
        keys = {
            "faculty": user,
            "subject": validated.pop("subject", None),
            "item": validated.pop("item"),
            "academic_year": validated.pop("academic_year", CURRENT_YEAR),
            "semester": validated.pop("semester", "I"),
        }
        validated.update(verify_status=VerifyStatus.PENDING, verified_by=None, verified_at=None, verification_remark="")
        existing = FileSubmission.objects.filter(**keys).first()
        if existing:
            for field, val in validated.items():
                setattr(existing, field, val)
            existing.save()
            return existing
        return FileSubmission.objects.create(**keys, **validated)


class VerifyDecisionSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=[VerifyStatus.VERIFIED, VerifyStatus.CORRECTION, VerifyStatus.REJECTED])
    remark = serializers.CharField(required=False, allow_blank=True, default="")


class DepartmentFileSerializer(serializers.ModelSerializer):
    uploaded_by_name = serializers.CharField(source="uploaded_by.full_name", read_only=True)

    class Meta:
        model = DepartmentFile
        fields = [
            "id", "department", "title", "academic_year", "semester", "attachment",
            "uploaded_by", "uploaded_by_name", "uploaded_at", "verify_status",
            "verified_at", "verification_remark"
        ]
        read_only_fields = ["id", "department", "uploaded_by", "uploaded_at", "verify_status", "verified_at", "verification_remark"]


# ---------- STUDENT COMPLAINTS (Direct by Student) ----------
class StudentComplaintSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source="department.name", read_only=True)
    reviewed_by_name = serializers.CharField(source="reviewed_by.full_name", read_only=True, default=None)

    class Meta:
        model = StudentComplaint
        fields = [
            "id", "prn_number", "student_name", "department", "department_name",
            "year", "semester", "category", "subject", "description",
            "status", "resolution_note", "reviewed_by_name", "created_at", "updated_at"
        ]
        read_only_fields = ["id", "status", "resolution_note", "reviewed_by_name", "created_at", "updated_at"]

    def validate_prn_number(self, value):
        val = str(value).strip()
        if not (len(val) == 14 and val.isdigit()):
            raise serializers.ValidationError("PRN Number must be exactly 14 numeric digits.")
        return val


class StudentComplaintUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentComplaint
        fields = ["status", "resolution_note"]


# ---------- FACULTY/HOD STUDENT REPORTS (Student Reports) ----------
class FacultyStudentReportSerializer(serializers.ModelSerializer):
    submitted_by_name = serializers.CharField(source="submitted_by.full_name", read_only=True)
    submitted_by_role = serializers.CharField(source="submitted_by.role", read_only=True)
    submitted_by_designation = serializers.CharField(source="submitted_by.designation", read_only=True)
    submitted_by_photo = serializers.CharField(source="submitted_by.photo", read_only=True)
    department_name = serializers.CharField(source="department.name", read_only=True)
    reviewed_by_name = serializers.CharField(source="reviewed_by.full_name", read_only=True, default=None)

    class Meta:
        model = FacultyStudentReport
        fields = [
            "id", "submitted_by", "submitted_by_name", "submitted_by_role",
            "submitted_by_designation", "submitted_by_photo", "student_name", "prn_number",
            "department", "department_name", "class_year", "title", "description",
            "status", "action_taken", "reviewed_by_name", "reviewed_at", "created_at"
        ]
        read_only_fields = ["id", "submitted_by", "department", "created_at"]


class FacultyStudentReportUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = FacultyStudentReport
        fields = ["status", "action_taken"]


# ---------- LOGIN REQUESTS ----------
class LoginRequestSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source="department.name", read_only=True, default=None)

    class Meta:
        model = LoginRequest
        fields = [
            "id", "full_name", "email", "department", "department_name",
            "designation", "qualification", "photo", "reason",
            "status", "created_at", "reviewed_at"
        ]
        read_only_fields = ["id", "created_at", "reviewed_at"]


# ---------- NAME CHANGE REQUESTS ----------
class NameChangeRequestSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    user_role = serializers.CharField(source="user.role", read_only=True)
    user_designation = serializers.CharField(source="user.designation", read_only=True)
    reviewed_by_name = serializers.CharField(source="reviewed_by.full_name", read_only=True, default=None)

    class Meta:
        model = NameChangeRequest
        fields = [
            "id", "user", "username", "user_role", "user_designation",
            "current_first_name", "current_last_name",
            "requested_first_name", "requested_last_name",
            "reason", "status", "decision_remarks",
            "created_at", "reviewed_at", "reviewed_by_name"
        ]
        read_only_fields = [
            "id", "user", "current_first_name", "current_last_name",
            "status", "decision_remarks", "created_at", "reviewed_at"
        ]

