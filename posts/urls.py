from django.urls import path
from . import views

app_name = 'posts'

urlpatterns = [
    path("new/", views.create_post, name="post_create"),
    path("<int:pk>/", views.post_detail, name="post_detail"),
    path("<int:pk>/report/", views.post_report, name="post_report"),

    path("<int:pk>/delete/", views.delete_post, name="post_delete"),
    path("<int:pk>/private/", views.post_private, name="post_private"),
    path("<int:pk>/unprivate/", views.post_unprivate, name="post_unprivate"),
    path("<int:pk>/flag/", views.flag_post, name="flag_post"),

    path("post_admin/", views.post_admin, name="post_admin"),
    path("post_admin/<int:flag_id>/resolve/", views.resolve_flag, name="resolve_flag"),
    path("post_admin/<int:post_id>/hide/", views.delete_post_admin, name="delete_post_admin"),
]