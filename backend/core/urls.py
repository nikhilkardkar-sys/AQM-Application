from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from . import views

router = DefaultRouter()

router.register("staff", views.StaffViewSet, basename="staff")
router.register("departments", views.DepartmentViewSet, basename="departments")
router.register("subjects", views.SubjectViewSet, basename="subjects")
router.register("checklist-items", views.ChecklistItemViewSet, basename="checklist-items")
router.register("submissions", views.FileSubmissionViewSet, basename="submissions")
router.register("department-files", views.DepartmentFileViewSet, basename="department-files")
router.register("student-complaints", views.StudentComplaintViewSet, basename="student-complaints")
router.register("student-reports", views.FacultyStudentReportViewSet, basename="student-reports")
router.register("login-requests", views.LoginRequestViewSet, basename="login-requests")
router.register("name-change-requests", views.NameChangeRequestViewSet, basename="name-change-requests")

urlpatterns = [
    # Auth APIs
    path("auth/login/", views.LoginView.as_view(), name="login"),
    path("auth/refresh/", TokenRefreshView.as_view(), name="refresh"),
    path("auth/me/", views.MeView.as_view(), name="me"),
    path("auth/change-password/", views.ChangePasswordView.as_view(), name="change-password"),
    path("auth/upload-photo/", views.UploadProfilePhotoView.as_view(), name="upload-photo"),

    # Public APIs (no login required)
    path("public/students/complaint/", views.StudentPublicComplaintView.as_view(), name="student-public-complaint"),
    path("public/login-requests/", views.PublicLoginRequestView.as_view(), name="public-login-requests"),
    path("public/forgot-password/", views.PublicForgotPasswordView.as_view(), name="public-forgot-password"),

    # Reports
    path("reports/staff-progress/", views.StaffProgressView.as_view(), name="staff-progress"),
    path("hod/faculty-status/", views.HODFacultyStatusView.as_view(), name="hod-faculty-status"),

    # Router URLs
    path("", include(router.urls)),
]
