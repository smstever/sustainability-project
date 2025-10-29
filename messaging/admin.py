from django.contrib import admin
from .models import Conversations, ConversationSettings, Block

admin.site.register(Conversations)
admin.site.register(ConversationSettings)
admin.site.register(Block)
