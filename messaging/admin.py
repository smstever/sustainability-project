from django.contrib import admin
from .models import Conversations, ConversationSettings, Block, Notification

admin.site.register(Conversations)
admin.site.register(ConversationSettings)
admin.site.register(Block)
admin.site.register(Notification)
