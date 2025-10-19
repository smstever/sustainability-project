from django.urls import path
from . import views

urlpatterns = [
    path('', views.login, name='login'),
    path('google/', views.google_login, name='google_login'),
    path('google_callback/', views.google_callback, name='google_callback'),
    path('signout/', views.signout, name='signout')
]