from django.http import HttpResponse
from django.shortcuts import render, redirect
from .models import Activities
from .forms import ActivitiesForm
from django.db import connection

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

# Source / AI Citation
# Description: Adapted for Postgres DB to add and retrieve data
# Source: Adapted from Stack Overflow post "How to pass the dynamic variable in the raw sql query using django mysql?"
#   (https://stackoverflow.com/questions/52166447/how-to-pass-the-dynamic-variable-in-raw-sql-query-using-django-mysql) 
def my_fave(request):
    favorites = Activities.objects.filter(favorited=True)
    topics = favorites.values_list("topic", flat=True).distinct()
    context = {"favorites": favorites, "topics": topics}
    return render(request, "activities/my_fave.html", context)

def input_data(request):
    activity_id = request.GET.get('activity_id')
    user_id = request.user.id
    error = ''

    input_value = None
    if request.method == "POST":
        input_value = request.POST.get('input')
        description = request.POST.get('description', '')
        remove_ids = request.POST.getlist('remove_ids')
        if description and not input_value:
            error = "Input value must be entered"
        elif input_value:
            with connection.cursor() as cursor:
                cursor.execute("INSERT INTO user_act_data (userid, activity_id, input, description, time_logged) VALUES (%s, %s, %s, %s, NOW());", [user_id, activity_id, input_value, description])
        if remove_ids:
            with connection.cursor() as cursor:
                for r_id in remove_ids:
                    cursor.execute("DELETE FROM user_act_data WHERE id = %s;", [r_id])

    with connection.cursor() as cursor:
        cursor.execute("SELECT id, input, description, time_logged FROM user_act_data WHERE userid = %s AND activity_id = %s ORDER BY time_logged DESC;", [user_id, activity_id])
        rows = cursor.fetchall()
        prev_logged = [{"id": r[0], "input": r[1], "description": r[2],"time_logged": r[3]} for r in rows]

        cursor.execute("SELECT title, topic FROM activities_activities WHERE id = %s;", [activity_id])
        rows = cursor.fetchone()
        activity = [{"title": rows[0], "topic": rows[1]}]

    context = {"activity": activity, "prev_logged": prev_logged, "error": error}
    return render(request, "activities/input_data.html", context)

def edit_data(request):
    entry_id = request.GET.get('entry_id')

    with connection.cursor() as cursor:
        cursor.execute("SELECT id, activity_id, input, description, time_logged FROM user_act_data WHERE id = %s;", [entry_id])
        rows = cursor.fetchone()
        entry = [{"id": rows[0], "activity_id": rows[1], "input": rows[2], "description": rows[3],"time_logged": rows[4]}]

        activity_id = entry[0]['activity_id']
        cursor.execute("SELECT title, topic FROM activities_activities WHERE id = %s;", [activity_id])
        rows = cursor.fetchone()
        activity = [{"title": rows[0], "topic": rows[1]}]
    
    if request.method == "POST":
        input_value = request.POST.get('new_input')
        description = request.POST.get('new_description')
        if input_value and description:
            with connection.cursor() as cursor:
                cursor.execute("UPDATE user_act_data SET input = %s, description = %s WHERE id = %s;", [input_value, description, entry_id])
        elif input_value:
            with connection.cursor() as cursor:
                cursor.execute("UPDATE user_act_data SET input = %s WHERE id = %s;", [input_value, entry_id])
        elif description:
            with connection.cursor() as cursor:
                cursor.execute("UPDATE user_act_data SET description = %s WHERE id = %s;", [description, entry_id])
        return redirect(f'/activities/edit_data/?entry_id={entry_id}')
        
    context = {"activity": activity, "entry": entry, "activity_id": activity_id}
    return render(request, "activities/edit_data.html", context)