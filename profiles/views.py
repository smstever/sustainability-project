from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import UserProfile
from posts.models import Post
from django.contrib.auth.models import Group

@staff_member_required
def profile_list(request):
    users = UserProfile.objects.all()
    suspended_group, _ = Group.objects.get_or_create(name="Suspended")

    for profile in users:
        profile.is_suspended = profile.user.groups.filter(id=suspended_group.id).exists()
    return render(request, 'profiles/profile_list.html', {'users': users})


def profile_detail(request, username):
    user = get_object_or_404(UserProfile, user__username=username)

    if request.user.is_authenticated and request.user == user.user:
        posts = (
            Post.objects.filter(author=request.user)
            .select_related("author")
            .prefetch_related("images")
            .order_by("-created_at")[:20]
        )
    else:
        posts = (
            Post.objects.filter(author=user.user, is_public=True)
            .select_related("author")
            .prefetch_related("images")
            .order_by("-created_at")[:20]
        )

    return render(request, 'profiles/profile_detail.html', {
        'user': user,
        'posts': posts,
    })

def profile_edit(request):
    user_profile, created = UserProfile.objects.get_or_create(user=request.user)
    show_delete_confirm = False
    error = None

    if request.method == 'POST':
        if 'delete_account' in request.POST:
            show_delete_confirm = True
        elif 'confirm_delete' in request.POST:
            request.user.delete()
            return redirect('home')
        elif 'cancel_delete' in request.POST:
            show_delete_confirm = False
        else:
            user_profile.name = request.POST.get('name', user_profile.name)
            user_profile.bio = request.POST.get('bio', user_profile.bio)
            user_profile.interests = request.POST.get('interests', user_profile.interests)

            if 'profile_picture' in request.FILES:
                picture = request.FILES['profile_picture']

                if not picture.content_type.startswith("image/"):
                    error = "Only image files are allowed."
                else:
                    user_profile.profile_picture = picture

            # Notification preferences
            user_profile.notify_messages = 'notify_messages' in request.POST
            user_profile.notify_event_updates = 'notify_event_updates' in request.POST
            user_profile.notify_mentions = 'notify_mentions' in request.POST
            user_profile.notify_other = 'notify_other' in request.POST

            if not error:
                user_profile.save()
                return redirect('profiles:profile_detail', username=request.user.username)

        return render(request, 'profiles/profile_edit.html', {
            'user_profile': user_profile,
            'show_delete_confirm': show_delete_confirm,
            'error': error,
        })

    return render(request, 'profiles/profile_edit.html', {'user_profile': user_profile})

@staff_member_required
def toggle_user_suspension(request, username):
    """
    Add/remove the user from the 'Suspended' group.
    Middleware will handle blocking them from the app.
    """
    user_profile = get_object_or_404(UserProfile, username=username)
    target_user = user_profile.user
    display_name = user_profile.name

    if request.method == "POST":
        suspended_group, _ = Group.objects.get_or_create(name="Suspended")

        if request.user == target_user:
            messages.error(request, "You cannot suspend your own account.")
            return redirect("profiles:profile_list")

        if target_user.groups.filter(id=suspended_group.id).exists():
            target_user.groups.remove(suspended_group)
            target_user.is_active = True
            target_user.save()
            messages.success(request, f"{display_name} has been reinstated.")
        else:
            target_user.is_active = True
            target_user.groups.add(suspended_group)
            target_user.save()
            messages.warning(request, f"{display_name} has been suspended.")

        return redirect("profiles:profile_list")

    return redirect("profiles:profile_list")
