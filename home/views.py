from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User, Group
from profiles.models import UserProfile
from django.db.models import Q
from posts.models import Post

def home(request):
    base_qs = (
        Post.objects
        .select_related("author")
        .prefetch_related("images")
    )

    if not request.user.is_authenticated:
        posts = (
            base_qs
            .filter(is_public=True)
            .order_by("-created_at")[:20]
        )
        return render(request, "home/home.html", {
            "posts": posts,
        })

    # Logged in: make sure profile exists
    profile, _ = UserProfile.objects.get_or_create(user=request.user)

    # If they haven’t finished onboarding, send them there
    if not profile.has_completed_onboarding:
        return redirect("onboarding:start")

    # Logged in + completed onboarding: show public + their private posts
    posts = (
        base_qs
        .filter(Q(is_public=True) | Q(author=request.user))
        .order_by("-created_at")[:20]
    )
    return render(request, "home/home.html", {
        "posts": posts,
    })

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
