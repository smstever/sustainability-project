from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from activities.models import Activities, FavoritedList, UserFavAct  
from profiles.models import UserProfile

def start(request):
    if not request.user.is_authenticated:
        return redirect("login:login")

    profile, _ = UserProfile.objects.get_or_create(user=request.user)

    if profile.has_completed_onboarding:
        return redirect("home")

    return redirect("onboarding:interests")

@login_required
def interests(request):
    topics = (
        Activities.objects
        .values_list("topic", flat=True)
        .distinct()
        .order_by("topic")
    )

    if request.method == "POST":
        selected_topics = request.POST.getlist("topics")

        profile = request.user.userprofile
        profile.interests = ", ".join(selected_topics)
        profile.save()

        if selected_topics:
            fav_list, _ = FavoritedList.objects.get_or_create(user=request.user)

            activities = Activities.objects.filter(topic__in=selected_topics)

            for act in activities:
                UserFavAct.objects.get_or_create(
                    favoritedList=fav_list,
                    activity=act,
                )
        return redirect("onboarding:norms")
    
    return render(
        request,
        "onboarding/interests.html",
        {"topics": topics},
    )

@login_required
def norms(request):
    if request.method == "POST":
        profile = request.user.userprofile
        profile.has_completed_onboarding = True
        profile.save()
        return redirect("home")

    return render(request, "onboarding/norms.html")
