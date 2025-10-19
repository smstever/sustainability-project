from django.shortcuts import render, get_object_or_404
from .models import Profile

def profile_list(request):
    profiles = Profile.objects.all()
    return render(request, 'profiles/profile_list.html', {'profiles': profiles})

def profile_detail(request, username):
    profile = get_object_or_404(Profile, username=username)
    return render(request, 'profiles/profile_detail.html', {'profile': profile})

def profile_edit(request):
    return render(request, 'profiles/profile_edit.html')