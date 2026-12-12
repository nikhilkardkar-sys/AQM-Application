import secrets
import string
import os
from django.contrib.auth import get_user_model
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.core.files.storage import default_storage
from django.http import HttpResponse
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import (
    ChecklistItem, Department, DepartmentFile, FacultyStudentReport,
    FileSubmission, FileType, LoginRequest, NameChangeRequest, Role, StudentComplaint, Subject, VerifyStatus,
    DEAN_AND_PRINCIPAL
)
from .permissions import (
    IsAQMDean, IsPrincipalOrDean, IsHOD, IsFacultyOrHOD,
    is_dean_or_principal, scope_by_user
)
from .serializers import (
    ChangePasswordSerializer, ChecklistItemSerializer, DepartmentFileSerializer,
    DepartmentSerializer, FacultyStudentReportSerializer, FacultyStudentReportUpdateSerializer,
    FileSubmissionSerializer, GenerateUserSerializer, LoginRequestSerializer,
    LoginSerializer, NameChangeRequestSerializer, StaffUpdateSerializer, StudentComplaintSerializer,
    StudentComplaintUpdateSerializer, SubjectSerializer, UserSerializer,
    VerifyDecisionSerializer
)
from .pdf_generator import generate_credentials_pdf_bytes

User = get_user_model()
FILE_PARSERS = [MultiPartParser, FormParser, JSONParser]
ALLOWED_PHOTO_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
MAX_PHOTO_BYTES = 5 * 1024 * 1024  # 5 MB


def _validate_and_save_photo(file_obj, prefix_tag):
    """Validate an uploaded image (type & size) and persist it under media/staff/."""
    ext = os.path.splitext(file_obj.name)[1].lower()
    if ext not in ALLOWED_PHOTO_EXTENSIONS:
        raise ValueError("Invalid photo format. Allowed formats: .jpg, .jpeg, .png, .webp.")
    if file_obj.size > MAX_PHOTO_BYTES:
        raise ValueError("Photo file size must be 5 MB or smaller.")
    filename = f"{prefix_tag}_{int(timezone.now().timestamp())}{ext}"
    saved_path = default_storage.save(f"staff/{filename}", file_obj)
    return f"/media/{saved_path}"


class IsAuthenticatedAny:
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        return self.has_permission(request, view)


# ====================== AUTH ======================
class LoginView(TokenObtainPairView):
    serializer_class = LoginSerializer
    permission_classes = [AllowAny]


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)


class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        s = ChangePasswordSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        if not request.user.check_password(s.validated_data["old_password"]):
            return Response({"detail": "Old password is incorrect."}, status=400)
        request.user.set_password(s.validated_data["new_password"])
        request.user.must_change_password = False
        request.user.save()
        return Response({"detail": "Password updated successfully."})


class UploadProfilePhotoView(APIView):
    """Allows any logged in faculty, HOD, Dean, or Principal to submit/update their profile photo."""
    permission_classes = [IsAuthenticated]
    parser_classes = FILE_PARSERS

    def post(self, request):
        file_obj = request.FILES.get("photo")
        if not file_obj:
            return Response({"detail": "No photo file provided."}, status=400)
        try:
            photo_url = _validate_and_save_photo(file_obj, f"staff_user_{request.user.id}")
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=400)
        request.user.photo = photo_url
        request.user.save()
        return Response({"photo": request.user.photo, "detail": "Profile photo updated successfully."})


# ====================== STAFF & ACCOUNT MANAGEMENT ======================
def _random_password(n=8):
    alphabet = "".join(c for c in string.ascii_letters + string.digits if c not in "0OIl1")
    return "".join(secrets.choice(alphabet) for _ in range(n))


ROLE_PREFIX = {
    Role.AQM_DEAN: "dean",
    Role.PRINCIPAL: "prin",
    Role.HOD: "hod",
    Role.FACULTY: "fac",
}


class StaffViewSet(viewsets.ModelViewSet):
    """
    Directory of staff accessible to authenticated college users.
    AQM Dean has top authority: generate, edit, suspend, or delete accounts.
    """
    queryset = User.objects.select_related("department").order_by("id")
    serializer_class = UserSerializer
    parser_classes = FILE_PARSERS

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [IsAuthenticatedAny()]
        return [IsAQMDean()]

    def get_queryset(self):
        qs = User.objects.select_related("department").order_by("id")
        p = self.request.query_params
        if self.action == "list" and p.get("active_only") == "1":
            qs = qs.filter(is_active=True)
        if p.get("department"):
            qs = qs.filter(department_id=p["department"])
        if p.get("role"):
            qs = qs.filter(role=p["role"])
        if p.get("q"):
            q = p["q"]
            qs = qs.filter(
                Q(first_name__icontains=q) | Q(last_name__icontains=q) |
                Q(designation__icontains=q) | Q(qualification__icontains=q) |
                Q(employee_id__icontains=q) | Q(username__icontains=q)
            )
        return qs

    @action(detail=False, methods=["get"], permission_classes=[IsAQMDean])
    def stats(self, request):
        qs = User.objects.all()
        by_role = {r["role"]: r["n"] for r in qs.values("role").annotate(n=Count("id"))}
        return Response({
            "total": qs.count(),
            "active": qs.filter(is_active=True).count(),
            "suspended": qs.filter(is_active=False).count(),
            "by_role": by_role
        })

    @action(detail=False, methods=["post"], permission_classes=[IsAQMDean])
    def generate(self, request):
        """AQM Dean creates a faculty/staff account without forcing default stock photos."""
        s = GenerateUserSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        d = s.validated_data
        dept = d.get("department")
        prefix = ROLE_PREFIX.get(d["role"], "fac") + (f"-{dept.code.lower()}" if dept else "")
        n = User.objects.filter(username__startswith=prefix).count() + 1
        username = f"{prefix}-{n:03d}"
        while User.objects.filter(username=username).exists():
            n += 1
            username = f"{prefix}-{n:03d}"

        photo_url = d.get("photo", "")
        photo_file = request.FILES.get("photo_file") or request.FILES.get("photo")
        if photo_file:
            try:
                photo_url = _validate_and_save_photo(photo_file, f"staff_gen_{username}")
            except ValueError as exc:
                return Response({"detail": str(exc)}, status=400)

        password = _random_password()
        user = User(
            username=username,
            first_name=d["first_name"],
            last_name=d["last_name"],
            role=d["role"],
            department=dept,
            email=d.get("email", ""),
            phone=d.get("phone", ""),
            employee_id=d.get("employee_id", ""),
            designation=d.get("designation", ""),
            qualification=d.get("qualification", ""),
            experience=d.get("experience", ""),
            photo=photo_url,  # Optional: no default forced
            must_change_password=True
        )
        user.set_password(password)
        user.save()
        return Response({
            "id": user.id,
            "login_id": username,
            "password": password,
            "role": user.role,
            "name": user.full_name
        }, status=201)

    def update(self, request, *args, **kwargs):
        """AQM Dean edits Faculty or HOD details."""
        partial = kwargs.pop("partial", False)
        instance = self.get_object()
        serializer = StaffUpdateSerializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(UserSerializer(instance).data)

    @action(detail=True, methods=["post"], permission_classes=[IsAQMDean])
    def suspend(self, request, pk=None):
        """AQM Dean suspends or reactivates a staff member."""
        user = self.get_object()
        if user == request.user:
            return Response({"detail": "Cannot suspend your own account."}, status=400)
        user.is_active = not user.is_active
        user.save()
        status_str = "Active" if user.is_active else "Suspended"
        return Response({"id": user.id, "is_active": user.is_active, "status": status_str, "detail": f"Account is now {status_str}."})

    def destroy(self, request, *args, **kwargs):
        """AQM Dean deletes a staff account."""
        user = self.get_object()
        if user == request.user:
            return Response({"detail": "Cannot delete your own account."}, status=400)
        user.delete()
        return Response({"detail": "Staff account deleted successfully."}, status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["post"], permission_classes=[IsAQMDean], url_path="reset-password")
    def reset_password(self, request, pk=None):
        user = self.get_object()
        password = _random_password()
        user.set_password(password)
        user.must_change_password = True
        user.save()
        return Response({"login_id": user.username, "password": password})

    @action(detail=False, methods=["get"], permission_classes=[IsAQMDean], url_path="credentials-pdf")
    def credentials_pdf(self, request):
        """Live dynamically-generated credentials PDF, strictly accessible only to AQM Dean."""
        pdf_data = generate_credentials_pdf_bytes()
        response = HttpResponse(pdf_data, content_type="application/pdf")
        response["Content-Disposition"] = 'attachment; filename="VVPIET_AQM_Credentials_List.pdf"'
        return response



# ====================== DEPARTMENTS & SUBJECTS ======================
class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.all().order_by("name")
    serializer_class = DepartmentSerializer

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [AllowAny()]
        return [IsAQMDean()]


class SubjectViewSet(viewsets.ModelViewSet):
    serializer_class = SubjectSerializer

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [IsAuthenticatedAny()]
        return [IsAQMDean()]

    def get_queryset(self):
        u = self.request.user
        qs = Subject.objects.select_related("department", "incharge").order_by("id")
        if not u.is_authenticated:
            return qs
        if u.role == Role.FACULTY:
            if self.request.query_params.get("all") == "1":
                return qs
            return qs.filter(incharge=u)
        elif u.role == Role.HOD:
            return qs.filter(department=u.department)
        return qs


# ====================== CHECKLIST & SUBMISSIONS ======================
class ChecklistItemViewSet(viewsets.ReadOnlyModelViewSet):
    """The 21 Academic Particulars and 10 Personal File items."""
    queryset = ChecklistItem.objects.all()
    serializer_class = ChecklistItemSerializer
    pagination_class = None
    permission_classes = [AllowAny]

    def get_queryset(self):
        qs = super().get_queryset()
        ft = self.request.query_params.get("file_type")
        return qs.filter(file_type=ft.upper()) if ft else qs


class FileSubmissionViewSet(viewsets.ModelViewSet):
    serializer_class = FileSubmissionSerializer
    parser_classes = FILE_PARSERS

    def get_permissions(self):
        if self.action == "verify":
            return [IsPrincipalOrDean()]
        return [IsAuthenticatedAny()]

    def get_queryset(self):
        qs = FileSubmission.objects.select_related("faculty", "subject", "item", "verified_by")
        qs = scope_by_user(self.request.user, qs)
        p = self.request.query_params
        for param, field in (
            ("faculty", "faculty_id"), ("subject", "subject_id"),
            ("file_type", "item__file_type"), ("verify_status", "verify_status"),
            ("department", "faculty__department_id"),
            ("academic_year", "academic_year"), ("semester", "semester")
        ):
            if p.get(param):
                qs = qs.filter(**{field: p[param]})
        return qs

    def perform_update(self, serializer):
        if serializer.instance.faculty_id != self.request.user.id and not is_dean_or_principal(self.request.user):
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("You can edit only your own submissions.")
        serializer.save()

    def perform_destroy(self, instance):
        if instance.faculty_id != self.request.user.id and not is_dean_or_principal(self.request.user):
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("You can delete only your own submissions.")
        instance.delete()

    @action(detail=True, methods=["post"])
    def verify(self, request, pk=None):
        """AQM Dean & Principal accept, request correction, or reject faculty submissions."""
        sub = self.get_object()
        s = VerifyDecisionSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        sub.verify_status = s.validated_data["status"]
        sub.verification_remark = s.validated_data["remark"]
        sub.verified_by = request.user
        sub.verified_at = timezone.now()
        sub.save()
        return Response(self.get_serializer(sub).data)

    @action(detail=False, methods=["get"], url_path="my-checklist")
    def my_checklist(self, request):
        """Faculty and HOD checklist screen showing current responses and verification states."""
        subject_id = request.query_params.get("subject")
        requested_ft = (request.query_params.get("file_type") or "").upper()
        if requested_ft in (FileType.ACADEMIC, FileType.PERSONAL):
            ft = requested_ft
        else:
            ft = FileType.ACADEMIC

        items = ChecklistItem.objects.filter(file_type=ft).order_by("sr_no")
        mine = FileSubmission.objects.filter(faculty=request.user, item__file_type=ft)
        if ft == FileType.ACADEMIC:
            if subject_id:
                mine = mine.filter(subject_id=subject_id)
            else:
                mine = mine.filter(subject__isnull=True)
        by_item = {s.item_id: s for s in mine}
        rows = []
        for it in items:
            s = by_item.get(it.id)
            rows.append({
                "item": it.id,
                "sr_no": it.sr_no,
                "title": it.title,
                "file_type": it.file_type,
                "submission_id": s.id if s else None,
                "available": s.available if s else False,
                "remark": s.remark if s else "",
                "attachment": request.build_absolute_uri(s.attachment.url) if s and s.attachment else None,
                "verify_status": s.verify_status if s else VerifyStatus.PENDING,
                "verification_remark": s.verification_remark if s else "",
                "verified_by_name": s.verified_by.full_name if s and s.verified_by else None
            })
        return Response(rows)


# ====================== DEPARTMENT FILES ======================
class DepartmentFileViewSet(viewsets.ModelViewSet):
    serializer_class = DepartmentFileSerializer
    parser_classes = FILE_PARSERS

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsHOD()]
        if self.action == "verify":
            return [IsPrincipalOrDean()]
        return [IsAuthenticatedAny()]

    def get_queryset(self):
        u = self.request.user
        qs = DepartmentFile.objects.select_related("department", "uploaded_by")
        if is_dean_or_principal(u):
            d = self.request.query_params.get("department")
            return qs.filter(department_id=d) if d else qs
        return qs.filter(department=u.department)

    def perform_create(self, serializer):
        serializer.save(uploaded_by=self.request.user, department=self.request.user.department)

    @action(detail=True, methods=["post"])
    def verify(self, request, pk=None):
        obj = self.get_object()
        s = VerifyDecisionSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        obj.verify_status = s.validated_data["status"]
        obj.verification_remark = s.validated_data["remark"]
        obj.verified_by, obj.verified_at = request.user, timezone.now()
        obj.save()
        return Response(self.get_serializer(obj).data)


# ====================== STUDENT COMPLAINTS (Direct by Student) ======================
class PublicThrottle(AnonRateThrottle):
    rate = "60/min"


class StudentPublicComplaintView(APIView):
    """
    Public student endpoint: no login/password required.
    Students submit 14-digit PRN, Department, Semester (1-8), Year, and Query/Problem.
    Only AQM Dean and Principal can view.
    """
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [PublicThrottle]

    def post(self, request):
        ser = StudentComplaintSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response({
            "detail": "Your query has been submitted directly to the AQM Dean & Principal.",
            "id": ser.data["id"]
        }, status=status.HTTP_201_CREATED)


class StudentComplaintViewSet(viewsets.ModelViewSet):
    """Only AQM Dean and Principal can see students queries/problems."""
    serializer_class = StudentComplaintSerializer
    permission_classes = [IsPrincipalOrDean]
    queryset = StudentComplaint.objects.select_related("department", "reviewed_by").all().order_by("-created_at")

    def get_serializer_class(self):
        if self.action in ("update", "partial_update"):
            return StudentComplaintUpdateSerializer
        return StudentComplaintSerializer

    def perform_update(self, serializer):
        serializer.save(reviewed_by=self.request.user)


# ====================== STUDENT REPORTS (Submitted by Faculty & HOD) ======================
class FacultyStudentReportViewSet(viewsets.ModelViewSet):
    """
    Faculty and HOD submit Student Grievance / Complaint to AQM Dean and Principal.
    AQM Dean and Principal review in 'Student Reports' with faculty/HOD profile information.
    """
    serializer_class = FacultyStudentReportSerializer
    queryset = FacultyStudentReport.objects.select_related("submitted_by", "department", "reviewed_by").all().order_by("-created_at")

    def get_permissions(self):
        if self.action in ("create",):
            return [IsFacultyOrHOD()]
        if self.action in ("update", "partial_update", "destroy"):
            return [IsPrincipalOrDean()]
        return [IsAuthenticatedAny()]

    def get_queryset(self):
        u = self.request.user
        qs = FacultyStudentReport.objects.select_related("submitted_by", "department", "reviewed_by").all().order_by("-created_at")
        if is_dean_or_principal(u):
            return qs
        if u.role == Role.HOD:
            return qs.filter(department=u.department)
        return qs.filter(submitted_by=u)

    def perform_create(self, serializer):
        serializer.save(submitted_by=self.request.user, department=self.request.user.department or Department.objects.first())

    def perform_update(self, serializer):
        serializer.save(reviewed_by=self.request.user, reviewed_at=timezone.now())


# ====================== LOGIN & ACCOUNT REQUESTS ======================
class PublicForgotPasswordView(APIView):
    """Staff submit forgot password request to AQM Dean."""
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [PublicThrottle]

    def post(self, request):
        query = (request.data.get("login_id_or_email") or "").strip()
        if not query:
            return Response({"detail": "Please enter your Login ID or registered official email."}, status=400)
        user = User.objects.filter(Q(username__iexact=query) | Q(email__iexact=query)).first()
        if not user:
            return Response({"detail": f"No account found matching '{query}'. Please check your Login ID or contact the AQM Dean."}, status=404)
        
        LoginRequest.objects.create(
            full_name=user.full_name,
            email=user.email or f"{user.username}@vvpengineering.org",
            department=user.department,
            designation=user.designation,
            qualification=user.qualification,
            reason=f"Password Reset Request submitted for account '{user.username}'."
        )
        return Response({
            "detail": f"Password reset request recorded for {user.full_name} ({user.username}). The AQM Dean has been notified to reset your access.",
            "username": user.username
        })


class PublicLoginRequestView(APIView):
    """New faculty/staff submit access request from the login screen with optional photo."""
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [PublicThrottle]
    parser_classes = FILE_PARSERS

    def post(self, request):
        data = request.data.copy() if hasattr(request.data, "copy") else dict(request.data)
        photo_file = request.FILES.get("photo_file") or request.FILES.get("photo")
        if photo_file:
            try:
                data["photo"] = _validate_and_save_photo(photo_file, "req_photo")
            except ValueError as exc:
                return Response({"detail": str(exc)}, status=400)
        elif "photo" in request.FILES:
            data.pop("photo", None)
        ser = LoginRequestSerializer(data=data)
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response({
            "detail": "Login request submitted. The AQM Dean will review and verify your request.",
            "id": ser.data["id"]
        }, status=status.HTTP_201_CREATED)


class LoginRequestViewSet(viewsets.ModelViewSet):
    """Only AQM Dean can verify all requested accounts."""
    serializer_class = LoginRequestSerializer
    permission_classes = [IsAQMDean]
    queryset = LoginRequest.objects.select_related("department", "reviewed_by").all().order_by("-created_at")

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        req = self.get_object()
        req.status = LoginRequest.Status.APPROVED
        req.reviewed_by = request.user
        req.reviewed_at = timezone.now()
        req.save()
        return Response(self.get_serializer(req).data)

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        req = self.get_object()
        req.status = LoginRequest.Status.REJECTED
        req.reviewed_by = request.user
        req.reviewed_at = timezone.now()
        req.save()
        return Response(self.get_serializer(req).data)


# ====================== QUALITY REPORTS ======================
class StaffProgressView(APIView):
    """Staff individual progress matrix: file completion + verification for AQM Dean, Principal, & HOD."""
    permission_classes = [IsAuthenticatedAny]

    def get(self, request):
        u = request.user
        if not (is_dean_or_principal(u) or u.role == Role.HOD):
            return Response({"detail": "Not allowed."}, status=403)
        staff = User.objects.filter(role__in=[Role.FACULTY, Role.HOD], is_active=True).select_related("department")
        if u.role == Role.HOD:
            staff = staff.filter(department=u.department)
        elif request.query_params.get("department"):
            staff = staff.filter(department_id=request.query_params["department"])
        n_academic = ChecklistItem.objects.filter(file_type=FileType.ACADEMIC).count() or 21
        data = []
        for f in staff:
            subj_count = Subject.objects.filter(incharge=f).count()
            expected = (subj_count if subj_count > 0 else 1) * n_academic
            subs = FileSubmission.objects.filter(faculty=f, item__file_type=FileType.ACADEMIC)
            done = subs.filter(available=True).count()
            verified = subs.filter(verify_status=VerifyStatus.VERIFIED).count()
            correction = subs.filter(verify_status=VerifyStatus.CORRECTION).count()
            rejected = subs.filter(verify_status=VerifyStatus.REJECTED).count()
            data.append({
                "faculty_id": f.id,
                "name": f.full_name,
                "login_id": f.username,
                "role": f.role,
                "department": f.department.name if f.department else "CSE",
                "expected_items": expected,
                "submitted_items": done,
                "verified_items": verified,
                "correction_items": correction,
                "rejected_items": rejected,
                "submitted_percent": round(100 * done / expected, 1),
                "verified_percent": round(100 * verified / expected, 1),
            })
        return Response(data)


class HODFacultyStatusView(APIView):
    permission_classes = [IsHOD]

    def get(self, request):
        faculty = User.objects.filter(role=Role.FACULTY, department=request.user.department, is_active=True)
        out = []
        for f in faculty:
            c = FileSubmission.objects.filter(faculty=f).aggregate(
                total=Count("id"),
                verified=Count("id", filter=Q(verify_status=VerifyStatus.VERIFIED)),
                correction=Count("id", filter=Q(verify_status=VerifyStatus.CORRECTION)),
                pending=Count("id", filter=Q(verify_status=VerifyStatus.PENDING)),
                rejected=Count("id", filter=Q(verify_status=VerifyStatus.REJECTED)),
            )
            out.append({"faculty_id": f.id, "name": f.full_name, **c})
        return Response(out)


class NameChangeRequestViewSet(viewsets.ModelViewSet):
    """
    Endpoints for staff, faculty, and Principal to request name corrections.
    Only AQM Dean can approve, reject, modify, or delete name change requests.
    """
    queryset = NameChangeRequest.objects.select_related("user", "reviewed_by").all()
    serializer_class = NameChangeRequestSerializer

    def get_permissions(self):
        if self.action in ("update", "partial_update", "destroy", "approve", "reject"):
            return [IsAQMDean()]
        return [IsAuthenticated()]

    def get_queryset(self):
        u = self.request.user
        if u.role == Role.AQM_DEAN:
            status_filter = self.request.query_params.get("status")
            if status_filter:
                return NameChangeRequest.objects.filter(status=status_filter).select_related("user", "reviewed_by")
            return NameChangeRequest.objects.select_related("user", "reviewed_by").all()
        return NameChangeRequest.objects.filter(user=u).select_related("user", "reviewed_by")

    def perform_create(self, serializer):
        u = self.request.user
        serializer.save(
            user=u,
            current_first_name=u.first_name,
            current_last_name=u.last_name,
            status=NameChangeRequest.Status.PENDING
        )

    @action(detail=True, methods=["post"], permission_classes=[IsAQMDean])
    def approve(self, request, pk=None):
        req_obj = self.get_object()
        if req_obj.status != NameChangeRequest.Status.PENDING:
            return Response({"detail": f"Request is already {req_obj.status}."}, status=400)

        target_user = req_obj.user
        target_user.first_name = req_obj.requested_first_name
        target_user.last_name = req_obj.requested_last_name
        target_user.save()

        req_obj.status = NameChangeRequest.Status.APPROVED
        req_obj.reviewed_by = request.user
        req_obj.reviewed_at = timezone.now()
        req_obj.decision_remarks = request.data.get("remarks", "Approved by AQM Dean")
        req_obj.save()

        return Response({
            "detail": f"Name successfully updated for {target_user.username} to {target_user.full_name}.",
            "new_name": target_user.full_name,
            "status": req_obj.status
        })

    @action(detail=True, methods=["post"], permission_classes=[IsAQMDean])
    def reject(self, request, pk=None):
        req_obj = self.get_object()
        if req_obj.status != NameChangeRequest.Status.PENDING:
            return Response({"detail": f"Request is already {req_obj.status}."}, status=400)

        req_obj.status = NameChangeRequest.Status.REJECTED
        req_obj.reviewed_by = request.user
        req_obj.reviewed_at = timezone.now()
        req_obj.decision_remarks = request.data.get("remarks", "Rejected by AQM Dean")
        req_obj.save()

        return Response({
            "detail": "Name change request rejected.",
            "status": req_obj.status
        })

