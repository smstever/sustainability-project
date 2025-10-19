from django.urls import path
from . import views

app_name = "onboarding"

urlpatterns = [
    path("", views.start, name="start"),
    path("interests/", views.interests, name="interests"),
    path("norms/", views.norms, name="norms"),
]
