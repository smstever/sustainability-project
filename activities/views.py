from django.http import HttpResponse
from django.shortcuts import render, redirect
from .models import Activities, FavoritedList, UserFavAct, UserActData, ActDescriptionOptions
from django.db import connection
from datetime import datetime

# Source / AI Citation
# Description: Formatting for template and getting lists from model correctly
# Source: Adapted from Stack Overflow post "How to get all values for a certain field in django ORM?"
#   (https://stackoverflow.com/questions/55237205/how-to-get-all-values-for-a-certain-field-in-django-orm)
def index(request):
    userid = request.user.id
    activity = Activities.objects.order_by("topic", "id")
    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM favorited_list WHERE userid = %s;", [userid])
        rows = cursor.fetchone()
        if(rows is None):
            cursor.execute("INSERT INTO favorited_list (userid) VALUES (%s);", [userid])
    favorited_list_id = FavoritedList.objects.get(user_id = userid).id
    favorited_acts = UserFavAct.objects.filter(favoritedList_id=favorited_list_id)
    search = request.GET.get('search', '')
    if search:
        activity = activity.filter(title__icontains=search)

    topics= Activities.objects.values_list("topic", flat=True).distinct().order_by('topic')
    filtered = request.GET.get('filter', 'all')
    if filtered != "all":
        topics = topics.filter(topic=filtered)

    if request.method == 'POST':
        a_id = request.POST.get('activity_id')
        if a_id:
            if(bool(request.POST.get('favorited'))):
                UserFavAct.objects.create(favoritedList_id=favorited_list_id, activity_id = a_id).save()
            else:
                UserFavAct.objects.filter(favoritedList_id=favorited_list_id).get(activity_id=a_id).delete()
    context = {"activity": activity, "topics": topics, "search": search, "favorited": favorited_acts.values_list('activity_id', flat=True)}
    return render(request, "activities/index.html", context)

def my_fave(request):
    userid = request.user.id
    activity = Activities.objects.order_by("topic", "id")
    favorited_list_id = FavoritedList.objects.get(user_id = userid).id
    fav_ids = UserFavAct.objects.filter(favoritedList_id=favorited_list_id).values_list('activity_id', flat=True)
    fav_acts = []
    topics = []
    for a in activity:
        if(a.id in fav_ids):
            fav_acts.append(a)
            if not (a.topic in topics):
                topics.append(a.topic)
    filtered = request.GET.get('filter', 'all')
    if filtered != "all":
        topics = topics.filter(topic=filtered)

    context = {"favorites": fav_acts, "topics": topics}
    return render(request, "activities/my_fave.html", context)

# Source / AI Citation
# Description: Adapted for Postgres DB to add and retrieve data
# Source: Adapted from Stack Overflow post "How to pass the dynamic variable in the raw sql query using django mysql?"
#   (https://stackoverflow.com/questions/52166447/how-to-pass-the-dynamic-variable-in-raw-sql-query-using-django-mysql) 
# Description: Adapted for Postgres DB to filter based on current day, week, month
# Source: Adapted from POPSQL article "How to Query Date and Time in PostgreSQL"
#   (https://popsql.com/learn-sql/postgresql/how-to-query-date-and-time-in-postgresql)
# Description: Adapted for Postgres DB to extract parts from timestamp
# Source: Adapted from GeeksforGeeks article "PostgreSQL - EXTRACT Function"
#   (https://www.geeksforgeeks.org/postgresql/postgresql-extract-function/) 
def input_data(request):
    a_id = request.GET.get('activity_id')
    userid = request.user.id
    description_options = ActDescriptionOptions.objects.filter(activity_id = a_id).order_by("id")
    with connection.cursor() as cursor:
        cursor.execute("SELECT EXTRACT(YEAR FROM date_joined) AS year, EXTRACT(MONTH FROM date_joined) AS month FROM auth_user WHERE id = %s;", [userid])
        rows = cursor.fetchall()
        joined = str(rows[0][0]) + '-' + str(rows[0][1])

    current_month = str(datetime.now().year) + '-' + str(datetime.now().month)
    error = ''
    clause = ""
    timespan = "all"

    input_value = None
    if request.method == "POST":
        input_value = request.POST.get('input')
        desc = request.POST.get('description')
        remove_ids = request.POST.getlist('remove_ids')
        specified = ""
    
        timespan = request.POST.get('time')
        if timespan == "month":
            specified = request.POST.get('specified_month')
            month = specified[5:7]
            year = specified[0:5]
            if month == '02' and year % 4 == 0:
                clause = " AND time_logged BETWEEN '" + specified + "-01' AND '" + specified + "-29'"
            elif month == '02':
                clause = " AND time_logged BETWEEN '" + specified + "-01' AND '" + specified + "-28'"
            elif month == '01' or month == '03' or month == '05' or month == '07' or month == '08' or month == '10' or month == '12':
                clause = " AND time_logged BETWEEN '" + specified + "-01' AND '" + specified + "-31'"
            else:
                clause = " AND time_logged BETWEEN '" + specified + "-01' AND '" + specified + "-30'"
        elif timespan == "week":
            clause = " AND time_logged > now() - interval '1 week'"
        elif timespan == "day":
            clause = " AND time_logged > now() - interval '1 day'"

        if desc and not input_value:
            error = "Input value must be entered"
        elif input_value:
            if '.' in input_value:
                input_value = input_value[0:input_value.index('.') + 1] + input_value[input_value.index('.') + 1:input_value.index('.') + 6]
            UserActData.objects.create(user_id=userid, activity = Activities.objects.get(id=a_id), input = input_value, description = ActDescriptionOptions.objects.get(id=int(desc)), time_logged = datetime.now()).save()
        if remove_ids:
            with connection.cursor() as cursor:
                for r_id in remove_ids:
                    cursor.execute("DELETE FROM user_act_data WHERE id = %s;", [r_id])
    else:
        specified = ""

    activity = [{"title": Activities.objects.get(id=a_id).title, "topic": Activities.objects.get(id=a_id).topic}]

    with connection.cursor() as cursor:
        cursor.execute("SELECT uad.id, uad.input, option.description, uad.time_logged FROM user_act_data uad JOIN act_description_options option ON uad.description = option.id WHERE uad.userid = %s AND uad.activity_id = %s" + clause + " ORDER BY uad.time_logged DESC;", [userid, a_id])
        rows = cursor.fetchall()
        prev_logged = [{"id": r[0], "input": r[1], "description": r[2],"time_logged": r[3]} for r in rows]

    context = {"activity": activity, "description_options": description_options, "prev_logged": prev_logged, "error": error, "selected": timespan, "joined": joined, "current_month": current_month, "specified": specified}
    return render(request, "activities/input_data.html", context)

def edit_data(request):
    entry_id = request.GET.get('entry_id')
    user_entry = UserActData.objects.get(id=entry_id)
    a_id = user_entry.activity.id
    description_options = ActDescriptionOptions.objects.filter(activity_id = a_id).order_by("id")
    error = ''

    entry = [{"id": user_entry.id, "activity_id": user_entry.activity, "input": user_entry.input, "description": user_entry.description.description,"time_logged": user_entry.time_logged}]
    activity = [{"title": Activities.objects.get(id=a_id).title, "topic": Activities.objects.get(id=a_id).topic}]

    if request.method == "POST":
        input_value = request.POST.get('new_input')
        desc = request.POST.get('new_description')
        if input_value and '.' in input_value:
            input_value = input_value[0:input_value.index('.') + 1] + input_value[input_value.index('.') + 1:input_value.index('.') + 6]

        if input_value:
            user_entry.input = input_value
        if desc:
            user_entry.description = ActDescriptionOptions.objects.get(id=int(desc))
        user_entry.save()
        return redirect(f'/activities/edit_data/?entry_id={entry_id}')
        
    context = {"activity": activity, "description_options": description_options, "entry": entry, "activity_id": a_id, "error": error}
    return render(request, "activities/edit_data.html", context)

def summary(request):
    userid = request.user.id
    calender = {"January": [], "February": [], "March": [], "April": [], "May": [], "June": [], "July": [], "August": [], "September": [], "October": [], "November": [], "December": []}
    calender_name = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]

    with connection.cursor() as cursor:
        total_logged = UserActData.objects.filter(user_id = userid).count()

        for i in range(1, 13):
            cursor.execute("SELECT COUNT(user_act_data.id), activities_activities.title, EXTRACT(MONTH FROM user_act_data.time_logged) AS month FROM user_act_data JOIN activities_activities ON user_act_data.activity_id = activities_activities.id WHERE user_act_data.userid = %s AND EXTRACT(MONTH FROM user_act_data.time_logged) = %s GROUP BY month, activities_activities.title ORDER BY month;", [userid, i])
            rows = cursor.fetchall()
            per_act = [{"count": r[0], "activity": r[1], "month": r[2]} for r in rows]
            month_name = calender_name[i - 1]
            calender[month_name] = per_act
    context = {"total_logged": total_logged, "calender": calender}
    return render(request, "activities/data_summary.html", context)