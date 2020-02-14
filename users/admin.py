from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User

class UserAdmin(BaseUserAdmin):
    model = User
    list_display = ['username', 'is_active', 'is_staff']
    search_fields = ['username']
    ordering = ['username']

admin.site.register(User, UserAdmin)
