from django.urls import path
from . import views

app_name = 'messaging'

urlpatterns = [
    path('', views.messages, name='messages'),
    path('send/', views.send, name='send'),
    path('create/', views.create_chat, name='create_chat'),
    path('search-users/', views.search_users, name='search_users'),
    path('notifications/', views.notifications, name='notifications'),
    path('notifications/mark-all-read/', views.mark_all_read, name='mark_all_read'),
    path('notifications/unread-count/', views.unread_count, name='unread_count'),
    path('notifications/mark-read/', views.mark_read, name='mark_read'),
    path('c/<int:conversation_id>/', views.chat_by_id, name='chat_by_id'),
    path('c/<int:conversation_id>/add-member/', views.add_member, name='add_member'),
    path('<str:username>/', views.chat, name='chat'),
    path('<int:conversation_id>/mute/', views.mute_conversation, name='mute_conversation'),
    path('<int:conversation_id>/leave/', views.leave_conversation, name='leave_conversation'),
    path('<int:conversation_id>/delete/', views.delete_conversation, name='delete_conversation'),
    path('block/<str:username>/', views.block_user, name='block_user'),
    path('unblock/<str:username>/', views.unblock_user, name='unblock_user'),
]