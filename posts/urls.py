from django.urls import path
from . import views

app_name = 'posts'

urlpatterns = [
    path("new/", views.create_post, name="post_create"),
    path("<int:pk>/", views.post_detail, name="post_detail"),
    path("<int:pk>/delete/", views.delete_post, name="post_delete"),
    path("post_admin/", views.post_admin, name="post_admin"),
]
