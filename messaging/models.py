from django.db import models
from django.contrib.auth.models import User
from django.contrib.postgres.fields import ArrayField
import json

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
  created_at = models.DateTimeField(auto_now_add=True)
  updated_at = models.DateTimeField(auto_now=True)

  def __str__(self):
    return f"Conversation participants: {', '.join(self.participants)}"

def get_chat_users(user):
  conversations = Conversations.objects.filter(participants__contains=[user])
  partners = set()
  for convo in conversations:
    # Check if user has left or deleted this conversation
    settings = ConversationSettings.objects.filter(conversation=convo, user__username=user).first()
    if settings and (settings.left_at or settings.deleted_at):
      continue
      
    for participant in convo.participants:
      if participant != user:
        partners.add(participant)
  return list(partners)

def get_chat(user, target_user):
  if not User.objects.filter(username=user).exists():
      return None
  if not User.objects.filter(username=target_user).exists():
      return None

  conversation, created = Conversations.objects.get_or_create(participants=sorted([user, target_user]))
  return conversation.messages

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

  # Create notification for recipient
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

  return conversation.messages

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
