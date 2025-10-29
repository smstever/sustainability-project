from django.shortcuts import render, HttpResponse, get_object_or_404, redirect
from django.http import JsonResponse
from django.utils import timezone
from django.contrib.auth.models import User
from django.contrib import messages
from .models import *

def messages(request):
  conversations = Conversations.objects.filter(participants__contains=[request.user.username])
  conversation_data = []
  
  for convo in conversations:
    # Check if user has left or deleted this conversation
    settings = ConversationSettings.objects.filter(conversation=convo, user=request.user).first()
    if settings and (settings.left_at or settings.deleted_at):
      continue
      
    # Get the other participant
    for participant in convo.participants:
      if participant != request.user.username:
        conversation_data.append({
          'username': participant,
          'conversation_id': convo.id
        })
        break
  
  return render(request, 'messaging/messages.html', {"conversations": conversation_data})

def chat(request, username):
  chat_history = get_chat(request.user.username, username)
  if chat_history == None: return HttpResponse("<h2>User not found<h2>")
  
  # Get conversation ID
  conversation = Conversations.objects.filter(participants__contains=[request.user.username, username]).first()
  conversation_id = conversation.id if conversation else None
  
  return render(request, 'messaging/chat.html', {
    "user": username, 
    "messages": chat_history,
    "conversation_id": conversation_id
  })

def send(request):
  print('post received')
  user = request.user.username
  target_user = request.POST.get("target_user")
  message = request.POST.get("message")

  messages = send_message(user, target_user, message)
  return JsonResponse({"messages": messages})

def mute_conversation(request, conversation_id):
  conversation = get_object_or_404(Conversations, id=conversation_id)
  settings, created = ConversationSettings.objects.get_or_create(
    conversation=conversation, 
    user=request.user
  )
  settings.muted = not settings.muted
  settings.save()
  return JsonResponse({"muted": settings.muted})

def leave_conversation(request, conversation_id):
  conversation = get_object_or_404(Conversations, id=conversation_id)
  settings, created = ConversationSettings.objects.get_or_create(
    conversation=conversation, 
    user=request.user
  )
  settings.left_at = timezone.now()
  settings.save()
  return JsonResponse({"success": True})

def delete_conversation(request, conversation_id):
  conversation = get_object_or_404(Conversations, id=conversation_id)
  settings, created = ConversationSettings.objects.get_or_create(
    conversation=conversation, 
    user=request.user
  )
  settings.deleted_at = timezone.now()
  settings.save()
  messages.success(request, 'Conversation deleted successfully')
  return redirect('messaging:messages')

def block_user(request, username):
  target_user = get_object_or_404(User, username=username)
  if target_user == request.user:
    return JsonResponse({"error": "Cannot block yourself"}, status=400)
  
  block, created = Block.objects.get_or_create(
    blocker=request.user,
    blocked=target_user
  )
  return JsonResponse({"success": True, "created": created})
