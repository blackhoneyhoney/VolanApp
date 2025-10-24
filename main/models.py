from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone

class Roles(models.Model):
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'roles'

    def __str__(self):
        return self.name

class Users(models.Model):
    SEX_CHOICES = [
        ('male', 'Male'),
        ('female', 'Female'),
    ]

    email = models.EmailField(unique=True, max_length=255)
    password_hash = models.CharField(max_length=255)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    sex = models.CharField(max_length=6, choices=SEX_CHOICES, blank=True, null=True)
    birthday = models.DateField(blank=True, null=True)
    avatar_url = models.URLField(max_length=500, blank=True, null=True)
    role = models.ForeignKey(Roles, on_delete=models.RESTRICT)
    description = models.TextField(blank=True, null=True)
    location = models.CharField(max_length=255, blank=True, null=True)
    is_verified = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    last_login = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'users'
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['first_name', 'last_name']),
            models.Index(fields=['location']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.email})"

class UserSkills(models.Model):
    SKILL_LEVEL_CHOICES = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('expert', 'Expert'),
    ]

    user = models.ForeignKey(Users, on_delete=models.CASCADE)
    skill_name = models.CharField(max_length=100)
    skill_level = models.CharField(max_length=12, choices=SKILL_LEVEL_CHOICES, default='intermediate')
    category = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'userskills'
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['skill_name']),
            models.Index(fields=['category']),
        ]

    def __str__(self):
        return f"{self.user.email} - {self.skill_name} ({self.skill_level})"

class UserInterests(models.Model):
    user = models.ForeignKey(Users, on_delete=models.CASCADE)
    interest_name = models.CharField(max_length=100)
    category = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'userinterests'
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['interest_name']),
            models.Index(fields=['category']),
        ]

    def __str__(self):
        return f"{self.user.email} - {self.interest_name}"

class UserGoals(models.Model):
    GOAL_TYPE_CHOICES = [
        ('friendship', 'Friendship'),
        ('collaboration', 'Collaboration'),
        ('learning', 'Learning'),
        ('mentoring', 'Mentoring'),
        ('job', 'Job'),
        ('networking', 'Networking'),
    ]

    user = models.ForeignKey(Users, on_delete=models.CASCADE)
    goal_type = models.CharField(max_length=13, choices=GOAL_TYPE_CHOICES)
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'usergoals'
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['goal_type']),
        ]

    def __str__(self):
        return f"{self.user.email} - {self.goal_type}"

class Matches(models.Model):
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

    user_from = models.ForeignKey(Users, on_delete=models.CASCADE, related_name='sent_matches')
    user_to = models.ForeignKey(Users, on_delete=models.CASCADE, related_name='received_matches')
    match_score = models.DecimalField(max_digits=3, decimal_places=2, validators=[MinValueValidator(0), MaxValueValidator(1)])
    skill_match_score = models.DecimalField(max_digits=3, decimal_places=2, blank=True, null=True, validators=[MinValueValidator(0), MaxValueValidator(1)])
    interest_match_score = models.DecimalField(max_digits=3, decimal_places=2, blank=True, null=True, validators=[MinValueValidator(0), MaxValueValidator(1)])
    goal_match_score = models.DecimalField(max_digits=3, decimal_places=2, blank=True, null=True, validators=[MinValueValidator(0), MaxValueValidator(1)])
    location_match_score = models.DecimalField(max_digits=3, decimal_places=2, blank=True, null=True, validators=[MinValueValidator(0), MaxValueValidator(1)])
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    match_context = models.CharField(max_length=10, choices=CONTEXT_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'matches'
        unique_together = ['user_from', 'user_to', 'match_context']
        indexes = [
            models.Index(fields=['user_from']),
            models.Index(fields=['user_to']),
            models.Index(fields=['match_score']),
            models.Index(fields=['status']),
            models.Index(fields=['match_context']),
        ]

    def __str__(self):
        return f"{self.user_from.email} -> {self.user_to.email} ({self.match_context})"

class Chats(models.Model):
    CHAT_TYPE_CHOICES = [
        ('direct', 'Direct'),
        ('group', 'Group'),
    ]

    name = models.CharField(max_length=255, blank=True, null=True)
    chat_type = models.CharField(max_length=6, choices=CHAT_TYPE_CHOICES)
    created_by = models.ForeignKey(Users, on_delete=models.CASCADE)
    avatar_url = models.URLField(max_length=500, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'chats'
        indexes = [
            models.Index(fields=['chat_type']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return self.name or f"Chat {self.id}"

class ChatParticipants(models.Model):
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('member', 'Member'),
    ]

    chat = models.ForeignKey(Chats, on_delete=models.CASCADE)
    user = models.ForeignKey(Users, on_delete=models.CASCADE)
    role = models.CharField(max_length=6, choices=ROLE_CHOICES, default='member')
    joined_at = models.DateTimeField(auto_now_add=True)
    left_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        db_table = 'chatparticipants'
        unique_together = ['chat', 'user']
        indexes = [
            models.Index(fields=['chat']),
            models.Index(fields=['user']),
        ]

    def __str__(self):
        return f"{self.user.email} in {self.chat.name or f'Chat {self.chat.id}'}"

class Messages(models.Model):
    MESSAGE_TYPE_CHOICES = [
        ('text', 'Text'),
        ('image', 'Image'),
        ('file', 'File'),
        ('system', 'System'),
    ]

    chat = models.ForeignKey(Chats, on_delete=models.CASCADE)
    sender = models.ForeignKey(Users, on_delete=models.CASCADE)
    content = models.TextField()
    message_type = models.CharField(max_length=6, choices=MESSAGE_TYPE_CHOICES, default='text')
    file_url = models.URLField(max_length=500, blank=True, null=True)
    file_size = models.IntegerField(blank=True, null=True)
    mime_type = models.CharField(max_length=100, blank=True, null=True)
    read_by = models.JSONField(blank=True, null=True)  # Stores list of user IDs who read the message
    is_edited = models.BooleanField(default=False)
    edited_at = models.DateTimeField(blank=True, null=True)
    parent_message = models.ForeignKey('self', on_delete=models.SET_NULL, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'messages'
        indexes = [
            models.Index(fields=['chat']),
            models.Index(fields=['sender']),
            models.Index(fields=['created_at']),
            models.Index(fields=['message_type']),
        ]

    def __str__(self):
        return f"Message {self.id} in Chat {self.chat.id}"

class Projects(models.Model):
    PROJECT_TYPE_CHOICES = [
        ('collaboration', 'Collaboration'),
        ('job', 'Job'),
        ('learning', 'Learning'),
        ('hobby', 'Hobby'),
        ('startup', 'Startup'),
    ]

    STATUS_CHOICES = [
        ('planning', 'Planning'),
        ('recruiting', 'Recruiting'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    LOCATION_TYPE_CHOICES = [
        ('remote', 'Remote'),
        ('onsite', 'Onsite'),
        ('hybrid', 'Hybrid'),
    ]

    title = models.CharField(max_length=255)
    description = models.TextField()
    created_by = models.ForeignKey(Users, on_delete=models.CASCADE)
    project_type = models.CharField(max_length=13, choices=PROJECT_TYPE_CHOICES)
    skills_required = models.JSONField(blank=True, null=True)  # Stores list of required skills
    status = models.CharField(max_length=11, choices=STATUS_CHOICES, default='planning')
    max_participants = models.IntegerField(default=1)
    deadline = models.DateField(blank=True, null=True)
    location_type = models.CharField(max_length=7, choices=LOCATION_TYPE_CHOICES, default='remote')
    location = models.CharField(max_length=255, blank=True, null=True)
    is_public = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'projects'
        indexes = [
            models.Index(fields=['project_type']),
            models.Index(fields=['status']),
            models.Index(fields=['created_by']),
        ]

    def __str__(self):
        return self.title

class ProjectMembers(models.Model):
    ROLE_CHOICES = [
        ('owner', 'Owner'),
        ('member', 'Member'),
        ('applicant', 'Applicant'),
        ('mentor', 'Mentor'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
        ('left', 'Left'),
    ]

    project = models.ForeignKey(Projects, on_delete=models.CASCADE)
    user = models.ForeignKey(Users, on_delete=models.CASCADE)
    role = models.CharField(max_length=9, choices=ROLE_CHOICES)
    status = models.CharField(max_length=9, choices=STATUS_CHOICES, default='pending')
    applied_at = models.DateTimeField(auto_now_add=True)
    joined_at = models.DateTimeField(blank=True, null=True)
    left_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        db_table = 'projectmembers'
        unique_together = ['project', 'user']
        indexes = [
            models.Index(fields=['project']),
            models.Index(fields=['user']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return f"{self.user.email} in {self.project.title}"

class Ratings(models.Model):
    CONTEXT_CHOICES = [
        ('project', 'Project'),
        ('learning', 'Learning'),
        ('friendship', 'Friendship'),
        ('mentoring', 'Mentoring'),
        ('collaboration', 'Collaboration'),
    ]

    from_user = models.ForeignKey(Users, on_delete=models.CASCADE, related_name='given_ratings')
    to_user = models.ForeignKey(Users, on_delete=models.CASCADE, related_name='received_ratings')
    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField(blank=True, null=True)
    context = models.CharField(max_length=13, choices=CONTEXT_CHOICES)
    project = models.ForeignKey(Projects, on_delete=models.SET_NULL, blank=True, null=True)
    is_visible = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'ratings'
        unique_together = ['from_user', 'to_user', 'context', 'project']
        indexes = [
            models.Index(fields=['to_user']),
            models.Index(fields=['context']),
            models.Index(fields=['rating']),
        ]

    def __str__(self):
        return f"Rating {self.rating} from {self.from_user.email} to {self.to_user.email}"

class Notifications(models.Model):
    NOTIFICATION_TYPE_CHOICES = [
        ('match', 'Match'),
        ('message', 'Message'),
        ('project', 'Project'),
        ('system', 'System'),
        ('rating', 'Rating'),
    ]

    ENTITY_TYPE_CHOICES = [
        ('user', 'User'),
        ('project', 'Project'),
        ('chat', 'Chat'),
        ('match', 'Match'),
    ]

    user = models.ForeignKey(Users, on_delete=models.CASCADE)
    title = models.CharField(max_length=255)
    message = models.TextField()
    notification_type = models.CharField(max_length=8, choices=NOTIFICATION_TYPE_CHOICES)
    related_entity_type = models.CharField(max_length=8, choices=ENTITY_TYPE_CHOICES, blank=True, null=True)
    related_entity_id = models.IntegerField(blank=True, null=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'notifications'
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['is_read']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"Notification for {self.user.email}: {self.title}"

class UserAnalytics(models.Model):
    user = models.ForeignKey(Users, on_delete=models.CASCADE)
    profile_views = models.IntegerField(default=0)
    matches_count = models.IntegerField(default=0)
    accepted_matches_count = models.IntegerField(default=0)
    projects_completed = models.IntegerField(default=0)
    average_rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)
    last_active = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'useranalytics'
        unique_together = ['user']
        indexes = [
            models.Index(fields=['user']),
        ]

    def __str__(self):
        return f"Analytics for {self.user.email}"