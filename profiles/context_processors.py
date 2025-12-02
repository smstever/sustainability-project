from .models import UserProfile

def nav_profile(request):
    if not request.user.is_authenticated:
        return {}

    try:
        profile = request.user.userprofile
    except UserProfile.DoesNotExist:
        return {}

    return {
        "nav_avatar_url": profile.display_picture_url,
    }
