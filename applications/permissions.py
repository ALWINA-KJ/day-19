from rest_framework import permissions

class IsCandidateUser(permissions.BasePermission):
    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        user_role = str(getattr(request.user, 'role', '')).upper()
        return user_role == 'CANDIDATE'

class IsApplicationOwner(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.candidate == request.user

class IsEmployerUser(permissions.BasePermission):
    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        
        # Check if user is superuser/staff
        if request.user.is_superuser or request.user.is_staff:
            return True

        # Check role directly on user model (case-insensitive)
        user_role = str(getattr(request.user, 'role', '')).upper()
        
        # Fallback: check role on profile model if attached
        if not user_role and hasattr(request.user, 'profile'):
            user_role = str(getattr(request.user.profile, 'role', '')).upper()

        return user_role == 'EMPLOYER'