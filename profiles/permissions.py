from rest_framework import permissions

class IsEmployerAndOwner(permissions.BasePermission):
    """Ensure user is logged in and only modifies their own job postings."""
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        return obj.employer == request.user