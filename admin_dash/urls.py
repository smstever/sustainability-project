from django.urls import path
from . import views

app_name = 'admin_dash'

urlpatterns = [
    path('', views.admin_dash, name='admin_dash'),
]