from django.shortcuts import render, HttpResponse, get_object_or_404, redirect
from django.http import JsonResponse
from django.utils import timezone
from django.contrib.auth.models import User
from django.contrib import messages as django_messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.db.models import Q

from profiles.models import UserProfile
from .models import *


def messages(request):
    conversations = get_user_conversations(request.user.username)

    conversation_list = []
    for convo in conversations:
        if convo.is_group:
            display_name = convo.get_display_name(exclude_user=request.user.username)
            conversation_list.append({
                'conversation_id': convo.id,
                'display_name': display_name,
                'is_group': True,
                'url': f'/messages/c/{convo.id}/'
            })
        else:
            other_participants = [p for p in convo.participants if p != request.user.username]
            if not other_participants:
                continue
            other_username = other_participants[0]
            user_profile = UserProfile.objects.filter(username=other_username).first()
            display_name = user_profile.name if user_profile else other_username
            conversation_list.append({
                'username': other_username,
                'display_name': display_name,
                'conversation_id': convo.id,
                'is_group': False,
                'url': f'/messages/{other_username}/'
            })

    return render(request, 'messaging/messages.html', {"conversations": conversation_list})


def chat(request, username):
    chat_history = get_chat(request.user.username, username)
    if chat_history is None:
        return HttpResponse("<h2>User not found</h2>")

    conversation = Conversations.objects.filter(
        participants__contains=[request.user.username, username],
        is_group=False
    ).first()
    conversation_id = conversation.id if conversation else None

    if conversation:
        settings, created = ConversationSettings.objects.get_or_create(
            conversation=conversation,
            user=request.user
        )
        if settings.deleted_at is not None or settings.left_at is not None:
            settings.deleted_at = None
            settings.left_at = None
            settings.save()

    if conversation_id:
        Notification.objects.filter(
            user=request.user,
            conversation_id=conversation_id,
            is_read=False
        ).update(is_read=True)

    is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'
    if is_ajax:
        is_blocked = Block.objects.filter(
            blocker=request.user,
            blocked__username=username
        ).exists()
        user_profile = get_object_or_404(UserProfile, username=username)
        return JsonResponse({
            "username": username,
            "user_display_name": user_profile.name,
            "conversation_id": conversation_id,
            "is_group": False,
            "participants": [request.user.username, username],
            "messages": chat_history or [],
            "is_blocked": is_blocked,
        })

    conversations = _build_conversation_list(request.user)
    user_profile = get_object_or_404(UserProfile, username=username)
    return render(request, 'messaging/messages.html', {
        "conversations": conversations,
        "user": username,
        "user_display_name": user_profile.name,
        "conversation_id": conversation_id,
        "is_group": False,
        "chat_messages": chat_history or [],
    })


def chat_by_id(request, conversation_id):
    conversation = get_object_or_404(Conversations, id=conversation_id)

    if request.user.username not in conversation.participants:
        return HttpResponse("<h2>Not authorized</h2>", status=403)

    settings, created = ConversationSettings.objects.get_or_create(
        conversation=conversation,
        user=request.user
    )
    if settings.deleted_at or settings.left_at:
        settings.deleted_at = None
        settings.left_at = None
        settings.save()

    Notification.objects.filter(
        user=request.user,
        conversation_id=conversation_id,
        is_read=False
    ).update(is_read=True)

    other_participants = [p for p in conversation.participants if p != request.user.username]
    if conversation.is_group:
        display_name = conversation.get_display_name(exclude_user=request.user.username)
    else:
        profile = UserProfile.objects.filter(username=other_participants[0]).first()
        display_name = profile.name if profile else other_participants[0]

    is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'
    if is_ajax:
        return JsonResponse({
            "conversation_id": conversation_id,
            "display_name": display_name,
            "participants": conversation.participants,
            "is_group": conversation.is_group,
            "messages": conversation.messages or [],
        })

    conversations = _build_conversation_list(request.user)
    return render(request, 'messaging/messages.html', {
        "conversations": conversations,
        "conversation_id": conversation_id,
        "display_name": display_name,
        "participants": conversation.participants,
        "is_group": conversation.is_group,
        "chat_messages": conversation.messages or [],
    })


def _build_conversation_list(current_user):
    conversations = get_user_conversations(current_user.username)

    result = []
    for convo in conversations:
        if convo.is_group:
            display_name = convo.get_display_name(exclude_user=current_user.username)
            result.append({
                'conversation_id': convo.id,
                'display_name': display_name,
                'is_group': True,
                'url': f'/messages/c/{convo.id}/'
            })
        else:
            other_participants = [p for p in convo.participants if p != current_user.username]
            if not other_participants:
                continue
            other_username = other_participants[0]
            user_profile = UserProfile.objects.filter(username=other_username).first()
            display_name = user_profile.name if user_profile else other_username
            result.append({
                'username': other_username,
                'display_name': display_name,
                'conversation_id': convo.id,
                'is_group': False,
                'url': f'/messages/{other_username}/'
            })
    return result


@login_required
def send(request):
    print('post received')
    user = request.user.username
    conversation_id = request.POST.get("conversation_id")
    target_user = request.POST.get("target_user")
    message = request.POST.get("message")

    if conversation_id:
        messages_list, error = send_message_to_conversation(user, int(conversation_id), message)
        if error:
            return JsonResponse({"error": error}, status=400)
        return JsonResponse({"messages": messages_list})

    elif target_user:
        messages_list, error = send_message(user, target_user, message)
        if error:
            return JsonResponse({"error": error}, status=400)
        return JsonResponse({"messages": messages_list})

    return JsonResponse({"error": "Missing conversation_id or target_user"}, status=400)


@login_required
@require_POST
def create_chat(request):
    import json
    try:
        data = json.loads(request.body)
        participants = data.get('participants', [])
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    if not participants:
        return JsonResponse({"error": "No participants specified"}, status=400)

    creator = request.user.username
    conversation, error = create_conversation(creator, participants)

    if error:
        return JsonResponse({"error": error}, status=400)

    return JsonResponse({
        "success": True,
        "conversation_id": conversation.id,
        "is_group": conversation.is_group,
        "url": f"/messages/c/{conversation.id}/" if conversation.is_group else f"/messages/{participants[0]}/"
    })


@login_required
def search_users(request):
    query = request.GET.get('q', '').strip()
    if len(query) < 2:
        return JsonResponse({"users": []})

    users = User.objects.filter(
        Q(username__icontains=query) | Q(first_name__icontains=query) | Q(last_name__icontains=query)
    ).exclude(username=request.user.username)[:10]

    result = []
    for user in users:
        profile = UserProfile.objects.filter(username=user.username).first()
        result.append({
            "username": user.username,
            "display_name": profile.name if profile else user.username
        })

    return JsonResponse({"users": result})


@login_required
@require_POST
def add_member(request, conversation_id):
    import json
    try:
        data = json.loads(request.body)
        new_username = data.get('username')
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    if not new_username:
        return JsonResponse({"error": "No username specified"}, status=400)

    conversation, error = add_participant_to_conversation(
        conversation_id,
        request.user.username,
        new_username
    )

    if error:
        return JsonResponse({"error": error}, status=400)

    return JsonResponse({
        "success": True,
        "participants": conversation.participants
    })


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


@require_POST
@login_required
def block_user(request, username):
    target_user = get_object_or_404(User, username=username)
    if target_user == request.user:
        return JsonResponse({"error": "Cannot block yourself"}, status=400)

    block, created = Block.objects.get_or_create(
        blocker=request.user,
        blocked=target_user
    )
    return JsonResponse({"success": True, "created": created})


@require_POST
@login_required
def unblock_user(request, username):
    target_user = get_object_or_404(User, username=username)
    if target_user == request.user:
        return JsonResponse({"error": "Cannot unblock yourself"}, status=400)

    deleted_count, _ = Block.objects.filter(
        blocker=request.user,
        blocked=target_user
    ).delete()

    if deleted_count == 0:
        return JsonResponse({"success": False, "error": "You had not blocked this user."})

    return JsonResponse({"success": True})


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

    notifications_list = Notification.objects.filter(
        user=request.user
    ).order_by('-created_at')

    return render(request, 'messaging/notifications.html', {
        'notifications': notifications_list
    })


@login_required
@require_POST
def mark_all_read(request):
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    return redirect('messaging:notifications')