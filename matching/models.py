from django.db import models


class Match(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
        ('blocked', 'Blocked'),
    ]

    CONTEXT_CHOICES = [
        ('friendship', 'Friendship'),
        ('project', 'Project'),
        ('learning', 'Learning'),
        ('mentoring', 'Mentoring'),
        ('job', 'Job'),
    ]

    user_from = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='sent_matches')
    user_to = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='received_matches')
    match_score = models.FloatField()  # ML score 0-1
    skill_match_score = models.FloatField(null=True, blank=True)
    interest_match_score = models.FloatField(null=True, blank=True)
    goal_match_score = models.FloatField(null=True, blank=True)
    location_match_score = models.FloatField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    match_context = models.CharField(max_length=20, choices=CONTEXT_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['user_from', 'user_to', 'match_context']