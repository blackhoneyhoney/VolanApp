from django.contrib import admin
from .models import Match

@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = ['user_from', 'user_to', 'match_score', 'status', 'match_context']
    list_filter = ['status', 'match_context']