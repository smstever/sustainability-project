from django.db import models
from django.contrib.auth.models import User
from django.contrib.postgres.fields import ArrayField
import json

from profiles.models import UserProfile


class Conversations(models.Model):
    participants = ArrayField(
        models.CharField(max_length=255),
        help_text="List of usernames in the conversation"
    )
    messages = ArrayField(
        models.TextField(),
        help_text="Stores conversations as an array of strings in the format '<username>: <message text>'",
        default=list
    )
    is_group = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Conversation participants: {', '.join(self.participants)}"

    def get_display_name(self, exclude_user=None):
        if self.is_group:
            filtered_usernames = [p for p in self.participants if p != exclude_user]
            profiles = UserProfile.objects.filter(user__username__in=filtered_usernames)
            username_to_name = {p.user.username: p.name for p in profiles}
            other_participants = [username_to_name.get(u, u) for u in filtered_usernames]
            return ", ".join(other_participants[:3]) + (f" +{len(other_participants) - 3}" if len(other_participants) > 3 else "")
        else:
            other = [p for p in self.participants if p != exclude_user]
            return other[0] if other else "Unknown"


def get_chat_users(user):
    conversations = Conversations.objects.filter(participants__contains=[user])
    partners = set()
    for convo in conversations:
        # check if user has left or deleted this conversation
        settings = ConversationSettings.objects.filter(conversation=convo, user__username=user).first()
        if settings and (settings.left_at or settings.deleted_at):
            continue

        for participant in convo.participants:
            if participant != user:
                partners.add(participant)
    return list(partners)


def get_user_conversations(user):
    conversations = Conversations.objects.filter(participants__contains=[user])
    result = []
    for convo in conversations:
        # check if user has left or deleted this conversation
        settings = ConversationSettings.objects.filter(conversation=convo, user__username=user).first()
        if settings and (settings.left_at or settings.deleted_at):
            continue
        result.append(convo)
    return result


def get_chat(user, target_user):
    if not User.objects.filter(username=user).exists():
        return None
    if not User.objects.filter(username=target_user).exists():
        return None

    conversation, created = Conversations.objects.get_or_create(
        participants=sorted([user, target_user]),
        is_group=False,
        defaults={'messages': []}
    )
    return conversation.messages


def get_chat_by_id(user, conversation_id):
    if not User.objects.filter(username=user).exists():
        return None

    try:
        conversation = Conversations.objects.get(id=conversation_id)
    except Conversations.DoesNotExist:
        return None

    if user not in conversation.participants:
        return None

    return conversation.messages


def create_conversation(creator_username, participant_usernames):
    all_participants = list(set([creator_username] + participant_usernames))
    
    # Validate all users exist
    for username in all_participants:
        if not User.objects.filter(username=username).exists():
            return None, f"User '{username}' does not exist"

    # Check participant limits
    if len(all_participants) < 2:
        return None, "Need at least 2 participants"
    if len(all_participants) > 10:
        return None, "Maximum 10 participants allowed"

    is_group = len(all_participants) > 2

    # for 1:1 chats, use get_or_create to avoid duplicates
    if not is_group:
        conversation, created = Conversations.objects.get_or_create(
            participants=sorted(all_participants),
            is_group=False,
            defaults={'messages': []}
        )
        return conversation, None

    # for group chats, always create new
    conversation = Conversations.objects.create(
        participants=sorted(all_participants),
        is_group=True
    )
    return conversation, None


def add_participant_to_conversation(conversation_id, adder_username, new_username):
    try:
        conversation = Conversations.objects.get(id=conversation_id)
    except Conversations.DoesNotExist:
        return None, "Conversation not found"

    if adder_username not in conversation.participants:
        return None, "You are not in this conversation"

    if not conversation.is_group:
        return None, "Cannot add participants to a direct chat"

    if not User.objects.filter(username=new_username).exists():
        return None, f"User '{new_username}' does not exist"

    if new_username in conversation.participants:
        return None, f"User '{new_username}' is already in this conversation"

    if len(conversation.participants) >= 10:
        return None, "Maximum 10 participants allowed"

    for participant in conversation.participants:
        if is_blocked(new_username, participant):
            return None, f"Cannot add user due to a block between users"

    conversation.participants = sorted([*conversation.participants, new_username])
    conversation.save()

    conversation.messages.append(f"__system__: {adder_username} added {new_username} to the group")
    conversation.save()

    return conversation, None


def is_blocked(user1, user2):
    return Block.objects.filter(
        models.Q(blocker__username=user1, blocked__username=user2) |
        models.Q(blocker__username=user2, blocked__username=user1)
    ).exists()


def get_blockers_in_conversation(sender_username, conversation):
    blockers = []
    for participant in conversation.participants:
        if participant != sender_username:
            if Block.objects.filter(blocker__username=participant, blocked__username=sender_username).exists():
                blockers.append(participant)
    return blockers


def send_message(user, target_user, message):
  print("send called")
  if not User.objects.filter(username=user).exists():
      return None
  if not User.objects.filter(username=target_user).exists():
      return None
  if user == target_user:
      return None
  
  # Check if user is blocked
  if Block.objects.filter(
    models.Q(blocker__username=user, blocked__username=target_user)
    | models.Q(blocker__username=target_user, blocked__username=user)
  ).exists():
      print(f"Message blocked between {user} and {target_user}")
      return None
  
  conversation, created = Conversations.objects.get_or_create(
      participants=sorted([user, target_user])
  )
  conversation.messages.append(f"{user}: {message}")
  conversation.save()
  print(f"Saved messages: {conversation.messages}")
  print("send called")
  if not User.objects.filter(username=user).exists():
      return None, "User not found"
  if not User.objects.filter(username=target_user).exists():
      return None, "Target user not found"

  if Block.objects.filter(
      models.Q(blocker__username=user, blocked__username=target_user)
      | models.Q(blocker__username=target_user, blocked__username=user)
  ).exists():
      print(f"Message blocked between {user} and {target_user}")
      return None, "Cannot send message - you are blocked by this user or have blocked them"

  conversation, created = Conversations.objects.get_or_create(
      participants=sorted([user, target_user]),
      is_group=False,
      defaults={'messages': []}
  )
  conversation.messages.append(f"{user}: {message}")
  conversation.save()
  print(f"Saved messages: {conversation.messages}")

  target_user_obj = User.objects.get(username=target_user)
  settings = ConversationSettings.objects.filter(conversation=conversation, user=target_user_obj).first()

  if not settings or not settings.muted:
      from profiles.models import UserProfile
      profile, _ = UserProfile.objects.get_or_create(user=target_user_obj)
      if profile.notify_messages:
          Notification.objects.create(
              user=target_user_obj,
              kind='message',
              conversation=conversation,
              message=f"New message from {user}",
              url=f"/messages/{user}/"
          )

  return conversation.messages, None


def send_message_to_conversation(user, conversation_id, message):
    if not User.objects.filter(username=user).exists():
        return None, "User not found"

    try:
        conversation = Conversations.objects.get(id=conversation_id)
    except Conversations.DoesNotExist:
        return None, "Conversation not found"

    if user not in conversation.participants:
        return None, "You are not in this conversation"

    blockers = get_blockers_in_conversation(user, conversation)
    if blockers:
        if conversation.is_group:
            return None, "Cannot send message - one or more users in this group has blocked you"
        else:
            return None, "Cannot send message - you are blocked by this user"

    # check if sender has blocked anyone (for 1:1 only)
    if not conversation.is_group:
        other_user = [p for p in conversation.participants if p != user][0]
        if Block.objects.filter(blocker__username=user, blocked__username=other_user).exists():
            return None, "Cannot send message - you have blocked this user"

    conversation.messages.append(f"{user}: {message}")
    conversation.save()

    for participant in conversation.participants:
        if participant != user:
            target_user_obj = User.objects.filter(username=participant).first()
            if target_user_obj:
                settings = ConversationSettings.objects.filter(
                    conversation=conversation, user=target_user_obj
                ).first()

                if not settings or not settings.muted:
                    from profiles.models import UserProfile
                    profile, _ = UserProfile.objects.get_or_create(user=target_user_obj)
                    if profile.notify_messages:
                        if conversation.is_group:
                            url = f"/messages/c/{conversation.id}/"
                            msg = f"New message from {user} in group chat"
                        else:
                            url = f"/messages/{user}/"
                            msg = f"New message from {user}"

                        Notification.objects.create(
                            user=target_user_obj,
                            kind='message',
                            conversation=conversation,
                            message=msg,
                            url=url
                        )

    return conversation.messages, None


class ConversationSettings(models.Model):
    conversation = models.ForeignKey(Conversations, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    muted = models.BooleanField(default=False)
    left_at = models.DateTimeField(null=True, blank=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('conversation', 'user')

    def __str__(self):
        return f"{self.user.username} - {self.conversation}"


class Block(models.Model):
    blocker = models.ForeignKey(User, on_delete=models.CASCADE, related_name='blocked_users')
    blocked = models.ForeignKey(User, on_delete=models.CASCADE, related_name='blocked_by')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('blocker', 'blocked')

    def __str__(self):
        return f"{self.blocker.username} blocked {self.blocked.username}"


class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    kind = models.CharField(max_length=50, default='message')
    conversation = models.ForeignKey(Conversations, on_delete=models.CASCADE, null=True, blank=True)
    message = models.CharField(max_length=255)
    url = models.CharField(max_length=255, blank=True)
    payload = models.TextField(blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.kind}"

    def get_payload(self):
        if self.payload:
            return json.loads(self.payload)
        return {}

    def set_payload(self, data):
        self.payload = json.dumps(data)


def create_event_update_notification(user, text, url=None):
    from profiles.models import UserProfile
    profile, _ = UserProfile.objects.get_or_create(user=user)
    if profile.notify_event_updates:
        Notification.objects.create(
            user=user,
            kind='event',
            message=text,
            url=url or ''
        )


def create_mention_notification(user, text, url=None):
    from profiles.models import UserProfile
    profile, _ = UserProfile.objects.get_or_create(user=user)
    if profile.notify_mentions:
        Notification.objects.create(
            user=user,
            kind='mention',
            message=text,
            url=url or ''
        )