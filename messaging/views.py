from django.shortcuts import render, HttpResponse
from .models import *

def messages(request):
  users = get_chat_users(request.user.username)
  return render(request, 'messaging/messages.html', {"users": users})

def chat(request, username):
  chat_history = get_chat(request.user.username, username)
  if chat_history == None: return HttpResponse("<h2>User not found<h2>")
  return render(request, 'messaging/chat.html', {"user": username, "messages": chat_history})
