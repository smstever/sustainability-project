from django.shortcuts import render

def home(request):
    return render(request, 'home/home.html')

def home(request):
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

    return render(request, "home/home.html", {"role": role})