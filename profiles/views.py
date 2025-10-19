from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import UserProfile

def profile_list(request):
    users = UserProfile.objects.all()
    return render(request, 'profiles/profile_list.html', {'users': users})

def profile_detail(request, username):
    user = get_object_or_404(UserProfile, user__username=username)
    return render(request, 'profiles/profile_detail.html', {'user': user})

@login_required
def profile_edit(request):
    user_profile, created = UserProfile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        user_profile.name = request.POST.get('name', user_profile.name)
        user_profile.bio = request.POST.get('bio', user_profile.bio)
        user_profile.interests = request.POST.get('interests', user_profile.interests)
        user_profile.save()
        return redirect('profiles:profile_detail', username=request.user.username)

    return render(request, 'profiles/profile_edit.html', {'user_profile': user_profile})
