from django.urls import path
from . import views

app_name = 'messaging'

urlpatterns = [
    path('', views.messages, name='messages'),
    path('send/', views.send, name='send'),
    path('notifications/', views.notifications, name='notifications'),
    path('notifications/mark-all-read/', views.mark_all_read, name='mark_all_read'),
    path('notifications/unread-count/', views.unread_count, name='unread_count'),
    path('notifications/mark-read/', views.mark_read, name='mark_read'),
    path('<str:username>/', views.chat, name='chat'),
    path('<int:conversation_id>/mute/', views.mute_conversation, name='mute_conversation'),
    path('<int:conversation_id>/leave/', views.leave_conversation, name='leave_conversation'),
    path('<int:conversation_id>/delete/', views.delete_conversation, name='delete_conversation'),
    path('block/<str:username>/', views.block_user, name='block_user'),
    path('unblock/<str:username>/', views.unblock_user, name='unblock_user'),
]