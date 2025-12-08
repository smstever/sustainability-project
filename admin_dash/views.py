from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render

@staff_member_required
def admin_dash(request):
    return render(request, "admin_dash/index.html", {})