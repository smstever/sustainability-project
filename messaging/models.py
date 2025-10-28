from django.db import models
from django.contrib.auth.models import User
from django.contrib.postgres.fields import ArrayField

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
  conversation, created = Conversations.objects.get_or_create(
      participants=sorted([user, target_user])
  )
  conversation.messages.append(f"{user}: {message}")
  conversation.save()
  print(f"Saved messages: {conversation.messages}")

  return conversation.messages
