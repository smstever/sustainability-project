from django.urls import path

from . import views

app_name = 'activities'

urlpatterns = [
    path("", views.index, name="index"),
    path("favorites/", views.my_fave, name="my_fave"),
]