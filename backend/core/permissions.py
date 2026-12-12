from rest_framework.permissions import BasePermission
from .models import Role, DEAN_AND_PRINCIPAL


def role_required(*roles):
    """Build a permission class allowing only the given roles (superuser always passes)."""

    class _RolePermission(BasePermission):
        def has_permission(self, request, view):
            u = request.user
            return bool(u and u.is_authenticated and (u.is_superuser or u.role in roles))

    return _RolePermission


IsAQMDean = role_required(Role.AQM_DEAN)
IsPrincipalOrDean = role_required(*DEAN_AND_PRINCIPAL)
IsHOD = role_required(Role.HOD, Role.AQM_DEAN)
IsFacultyOrHOD = role_required(Role.FACULTY, Role.HOD, Role.AQM_DEAN, Role.PRINCIPAL)
IsDeanOrHOD = role_required(Role.AQM_DEAN, Role.HOD)


def is_dean_or_principal(user):
    return user.is_superuser or user.role in DEAN_AND_PRINCIPAL


def scope_by_user(user, qs, faculty_field="faculty", dept_field="faculty__department"):
    """AQM Dean and Principal see everything, HOD sees own department, faculty sees only own records."""
    if is_dean_or_principal(user):
        return qs
    if user.role == Role.HOD:
        return qs.filter(**{dept_field: user.department})
    return qs.filter(**{faculty_field: user})
