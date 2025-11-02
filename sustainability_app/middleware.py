from django.shortcuts import redirect
from django.urls import reverse

from django.core.exceptions import PermissionDenied
from django.conf import settings

EXEMPT_PREFIXES = ['/login/', '/admin/','']
ADMIN_ONLY_PREFIXES = ['/profiles/list/']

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

class SuspendedUserMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path

        # let these through
        allowed_prefixes = (
            "/login/",
            "/logout/",
            "/suspended/",
            "/admin/",
            "/accounts/",
            "/static/",
            "/media/",
        )
        if any(path.startswith(p) for p in allowed_prefixes):
            return self.get_response(request)

        user = request.user
        if user.is_authenticated and user.groups.filter(name="Suspended").exists():
            return redirect(reverse("suspended"))

        return self.get_response(request)
