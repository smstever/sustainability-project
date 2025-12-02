from django.urls import path

from . import views

app_name = 'activities'

urlpatterns = [
    path("", views.index, name="index"),
    path("favorites/", views.my_fave, name="my_fave"),
    path("input_data/", views.input_data, name="input_data"),
    path("edit_data/", views.edit_data, name="edit_data"),
    path("data_summary/", views.summary, name="data_summary")
]