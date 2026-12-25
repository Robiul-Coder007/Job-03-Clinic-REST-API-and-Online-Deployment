from rest_framework.permissions import BasePermission, SAFE_METHODS

class IsAdminOrReadOnly(BasePermission):
    """
    Anyone can read.
    Only admin can delete.
    Authenticated users can add and update.
    """

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True

        if request.method in ['POST', 'PUT', 'PATCH']:
            return bool(request.user and request.user.is_authenticated)

        if request.method == 'DELETE':
            return bool(request.user and request.user.is_authenticated and request.user.is_staff)
        
        return False