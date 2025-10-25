from django.contrib import admin
from .models import User, Role, UserSkill, UserInterest

@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ['name', 'description']

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ['email', 'first_name', 'last_name', 'role', 'is_verified']
    list_filter = ['role', 'is_verified']
    search_fields = ['email', 'first_name', 'last_name']

@admin.register(UserSkill)
class UserSkillAdmin(admin.ModelAdmin):
    list_display = ['user', 'name', 'level', 'category']
    list_filter = ['level', 'category']

@admin.register(UserInterest)
class UserInterestAdmin(admin.ModelAdmin):
    list_display = ['user', 'name', 'category']
    list_filter = ['category']

