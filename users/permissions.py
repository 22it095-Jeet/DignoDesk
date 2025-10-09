from rest_framework.permissions import BasePermission


class IsPatientUser(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and getattr(request.user, "role", None) == getattr(request.user.__class__.Roles, "PATIENT")


class IsLabOwner(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and getattr(request.user, "role", None) == getattr(request.user.__class__.Roles, "LABORATORY")

