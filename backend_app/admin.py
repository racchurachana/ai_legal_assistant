from django.contrib import admin
from .models import User, Admin, LegalDocument, ChatSession, ChatMessage, UserLog

# Register your models in the Django admin interface
@admin.register(Admin)
class AdminAdmin(admin.ModelAdmin):
    list_display = ('admin_id', 'username', 'email', 'last_login')
    search_fields = ('username', 'email')

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('user_id', 'username', 'email', 'role', 'created_at')
    search_fields = ('username', 'email')

@admin.register(LegalDocument)
class LegalDocumentAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'uploaded_by', 'created_at')
    search_fields = ('title',)
    list_filter = ('created_at',)

@admin.register(ChatSession)
class ChatSessionAdmin(admin.ModelAdmin):
    list_display = ('session_id', 'user', 'started_at', 'ended_at')
    search_fields = ('user__username',)

@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ('message_id', 'session', 'sender', 'timestamp')
    search_fields = ('message_text',)
    list_filter = ('sender',)

@admin.register(UserLog)
class UserLogAdmin(admin.ModelAdmin):
    list_display = ('log_id', 'user', 'action', 'timestamp')
    search_fields = ('user__username', 'action')
    list_filter = ('timestamp',)
