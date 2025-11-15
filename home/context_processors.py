from profiles.models import UserProfile

def user_role(request):
    role = "Guest"
    user_profile = None

    if request.user.is_authenticated:
        user_profile, created = UserProfile.objects.get_or_create(user=request.user)

        if request.user.is_superuser:
            role = "Admin"
        elif request.user.is_staff:
            role = "Staff"
        elif request.user.groups.filter(name="Moderators").exists():
            role = "Moderator"
        else:
            role = "User"

    return {
        "role": role,
        "user_profile": user_profile,
    }
