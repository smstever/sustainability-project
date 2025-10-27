from django.shortcuts import render

users = ["temp1", "temp2", "temp3"]

def messages(request):
  return render(request, 'messaging/messages.html', {"users": users})

def chat(request, username):
  messages = [f"{username}: temp msg", "me: temp msg 2"]
  return render(request, 'messaging/chat.html', {"user": username, "messages": messages})