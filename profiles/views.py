from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render, redirect, get_object_or_404
from .models import UserProfile
from posts.models import Post

@staff_member_required
def profile_list(request):
    users = UserProfile.objects.all()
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