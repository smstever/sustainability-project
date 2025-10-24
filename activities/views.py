from django.http import HttpResponse
from django.shortcuts import render, redirect
from .models import Activities
from .forms import ActivitiesForm


# Source / AI Citation
# Description: Formatting for template and getting lists from model correctly
# Source: Adapted from Stack Overflow post "How to get all values for a certain field in django ORM?"
#   (https://stackoverflow.com/questions/55237205/how-to-get-all-values-for-a-certain-field-in-django-orm)
def index(request):
    activity = Activities.objects.order_by("topic")
    search = request.GET.get('search', '')
    if search:
        activity = activity.filter(title__icontains=search)

    topics= Activities.objects.values_list("topic", flat=True).distinct()
    checked = ActivitiesForm()
    
    if request.method == 'POST':
        activity_id = request.POST.get('activity_id')
        if activity_id:
            a = Activities.objects.get(id=activity_id)
            a.favorited = bool(request.POST.get('favorited'))
            a.save()
        return redirect('/activities')
    context = {"activity": activity, "topics": topics, "search": search}
    return render(request, "activities/index.html", context)


def my_fave(request):
    favorites = Activities.objects.filter(favorited=True)
    topics = favorites.values_list("topic", flat=True).distinct()
    context = {"favorites": favorites, "topics": topics}
    return render(request, "activities/my_fave.html", context)