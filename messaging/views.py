from django.shortcuts import render, HttpResponse, get_object_or_404, redirect
from django.http import JsonResponse
from django.utils import timezone
from django.contrib.auth.models import User
from django.contrib import messages as django_messages
from django.contrib.auth.decorators import login_required
from .models import *

def messages(request):
  users = get_chat_users(request.user.username)
  
  # Get conversation IDs for each user
  conversations = []
  for user in users:
    conversation = Conversations.objects.filter(participants__contains=[request.user.username, user]).first()
    if conversation:
      conversations.append({
        'username': user,
        'conversation_id': conversation.id
      })
  
  return render(request, 'messaging/messages.html', {"conversations": conversations})

def chat(request, username):
  chat_history = get_chat(request.user.username, username)
  if chat_history == None: return HttpResponse("<h2>User not found<h2>")
  
  # Get conversation ID
  conversation = Conversations.objects.filter(participants__contains=[request.user.username, username]).first()
  conversation_id = conversation.id if conversation else None
  
  # Mark notifications as read for this conversation
  if conversation_id:
    Notification.objects.filter(
      user=request.user,
      conversation_id=conversation_id,
      is_read=False
    ).update(is_read=True)
  
  # Mark individual notification as read if clicked
  notification_id = request.GET.get('notification_id')
  if notification_id:
    Notification.objects.filter(
      user=request.user,
      id=notification_id,
      is_read=False
    ).update(is_read=True)
  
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
  
  if request.headers.get('Content-Type') == 'application/json':
    return JsonResponse({"success": True})
  else:
    django_messages.success(request, 'Conversation deleted successfully')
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

@login_required
def unread_count(request):
  count = Notification.objects.filter(user=request.user, is_read=False).count()
  return JsonResponse({"count": count})

@login_required
def mark_read(request):
  conversation_id = request.GET.get('conversation_id')
  if conversation_id:
    Notification.objects.filter(
      user=request.user, 
      conversation_id=conversation_id, 
      is_read=False
    ).update(is_read=True)
  return JsonResponse({"success": True})

@login_required
def notifications(request):
  notification_id = request.GET.get('notification_id')
  if notification_id:
    Notification.objects.filter(
      user=request.user,
      id=notification_id,
      is_read=False
    ).update(is_read=True)
    return redirect('messaging:notifications')
  
  notifications_list = Notification.objects.filter(user=request.user).order_by('-created_at')
  return render(request, 'messaging/notifications.html', {'notifications': notifications_list})

@login_required
def mark_all_read(request):
  Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
  return redirect('messaging:notifications')
