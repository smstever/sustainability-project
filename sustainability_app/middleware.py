from django.shortcuts import redirect
from django.conf import settings

EXEMPT_PREFIXES = ['/login/', '/admin/']

class LoginRequiredMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Skip exempt URLs
        if not request.user.is_authenticated and not any(request.path.startswith(prefix) for prefix in EXEMPT_PREFIXES):
            return redirect('/login/')
        response = self.get_response(request)
        return response