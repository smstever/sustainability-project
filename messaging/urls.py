from django.urls import path
from . import views

app_name = 'messaging'

urlpatterns = [
    path('', views.messages, name='messages'),
    path('send/', views.send, name='send'),
    path('<str:username>/', views.chat, name='chat')
]