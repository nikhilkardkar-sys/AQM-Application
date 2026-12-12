from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from . import models

admin.site.register(models.User, UserAdmin)
for m in (
    models.Department,
    models.Subject,
    models.ChecklistItem,
    models.FileSubmission,
    models.DepartmentFile,
    models.StudentComplaint,
    models.FacultyStudentReport,
    models.LoginRequest,
):
    admin.site.register(m)
