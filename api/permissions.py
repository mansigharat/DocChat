from rest_framework.permissions import SAFE_METHODS, BasePermission

class NotDemoUser(BasePermission):
    message = "The demo account is read-only. You can still ask questions."

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True

        return request.user.get_username().lower() != "demouser"
