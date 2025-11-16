from django.shortcuts import redirect
from django.urls import reverse

from django.core.exceptions import PermissionDenied
from django.template.loader import render_to_string
from django.utils.deprecation import MiddlewareMixin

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

# class NavbarMiddleware(MiddlewareMixin):
#     """
#     Automatically injects the navbar into all HTML responses,
#     even if the view used render() and returned HttpResponse.
#     """

#     def __call__(self, request):
#         response = self.get_response(request)

#         content_type = response.get('Content-Type', '')
#         if hasattr(response, 'content') and 'html' in content_type.lower():
#             try:
#                 content = response.content.decode(getattr(response, 'charset', 'utf-8'))

#                 context = getattr(response, 'context_data', {}) or {}
#                 if context.get('hide_navbar'):
#                     return response

#                 navbar_html = render_to_string('partials/navbar.html', {'request': request})

#                 body_index = content.lower().find('<body')
#                 if body_index != -1:
#                     body_end = content.find('>', body_index)
#                     if body_end != -1:
#                         content = content[:body_end+1] + navbar_html + content[body_end+1:]
#                         response.content = content.encode(getattr(response, 'charset', 'utf-8'))

#             except Exception as e:
#                 print("NavbarMiddleware error:", e)

#         return response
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
