from django.urls import path
from . import views

app_name = 'profiles'

urlpatterns = [
    path('', views.profile_list, name='profile_list'),
    path('list/', views.profile_list, name='profile_list'),
    path('<str:username>/', views.profile_detail, name='profile_detail'),
    path('edit/me/', views.profile_edit, name='profile_edit'),
    path(
        "<str:username>/toggle-suspension/",
        views.toggle_user_suspension,
        name="toggle_user_suspension",
    ),
]