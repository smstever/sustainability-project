from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User, Group
from profiles.models import UserProfile

def home(request):
    user, created = UserProfile.objects.get_or_create(user=request.user)
    role = "Guest"
    if request.user.is_authenticated:
        if request.user.is_superuser:
            role = "Admin"
        elif request.user.is_staff:
            role = "Staff"
        elif request.user.groups.filter(name="Moderators").exists():
            role = "Moderator"
        else:
            role = "User"

    return render(request, "home/home.html", {"role": role, "user": user})

@login_required
def suspended(request):
    return render(request, "home/suspended.html")


def _is_admin(user):
    return user.is_staff or user.is_superuser

@login_required
@user_passes_test(_is_admin)
def suspend_user(request, username):
    target = get_object_or_404(User, username=username)
    if target.is_superuser:
        return render(request, "home/suspended.html", {
            "error": "Cannot suspend this account."
        })
    suspended_group, _ = Group.objects.get_or_create(name="Suspended")
    target.groups.add(suspended_group)
    target.save()

    return redirect("home")

@login_required
@user_passes_test(_is_admin)
def reinstate_user(request, username):
    target = get_object_or_404(User, username=username)
    suspended_group, _ = Group.objects.get_or_create(name="Suspended")
    target.groups.remove(suspended_group)
    target.save()
    return redirect("home")
