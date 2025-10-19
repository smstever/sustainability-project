from django.shortcuts import redirect
from django.core.exceptions import PermissionDenied
from django.conf import settings

EXEMPT_PREFIXES = ['/login/', '/admin/','']
ADMIN_ONLY_PREFIXES = ['/profiles/profile_list/']

class LoginRequiredMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Skip exempt URLs
        if not request.user.is_authenticated and not any(request.path.startswith(prefix) for prefix in EXEMPT_PREFIXES):
            return redirect('login')

        # Restrict admin-only URLs
        if any(request.path.startswith(prefix) for prefix in ADMIN_ONLY_PREFIXES):
            if not request.user.is_staff:
                raise PermissionDenied

        response = self.get_response(request)
        return response