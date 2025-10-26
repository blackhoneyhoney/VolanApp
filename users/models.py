from django.contrib.auth.models import AbstractUser
from django.db import models


class Role(models.Model):
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

    class Meta:
        db_table = 'users_role'  # Явно указываем имя таблицы


class User(AbstractUser):
    SEX_CHOICES = [
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
    ]

    email = models.EmailField(unique=True)
    sex = models.CharField(max_length=10, choices=SEX_CHOICES, null=True, blank=True)
    birthday = models.DateField(null=True, blank=True)
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    role = models.ForeignKey(Role, on_delete=models.PROTECT, null=True, blank=True)
    description = models.TextField(blank=True)
    location = models.CharField(max_length=255, blank=True)
    is_verified = models.BooleanField(default=False)
    rating = models.FloatField(default=5.0)
    experience = models.IntegerField(default=0)
    specialization = models.CharField(max_length=100, blank=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']  # Django требует это поле

    def save(self, *args, **kwargs):
        # Создаем username из email если не указан
        if not self.username:
            self.username = self.email

        # Устанавливаем роль по умолчанию если не указана
        if not self.role_id:
            default_role, created = Role.objects.get_or_create(
                name='user',
                defaults={'description': 'Обычный пользователь'}
            )
            self.role = default_role

        # Убедимся что пользователь активен
        self.is_active = True

        super().save(*args, **kwargs)

    def __str__(self):
        return self.email

    class Meta:
        db_table = 'users_user'  # Явно указываем имя таблицы


class UserSkill(models.Model):
    LEVEL_CHOICES = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('expert', 'Expert'),
    ]

    CATEGORY_CHOICES = [
        ('programming', 'Программирование'),
        ('design', 'Дизайн'),
        ('business', 'Бизнес'),
        ('other', 'Другое'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='skills')
    name = models.CharField(max_length=100)
    level = models.CharField(max_length=20, choices=LEVEL_CHOICES, default='intermediate')
    category = models.CharField(max_length=100, choices=CATEGORY_CHOICES, default='other')
    proficiency = models.IntegerField(default=50)

    class Meta:
        db_table = 'users_userskill'


class UserInterest(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='interests')
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=100, blank=True)

    class Meta:
        db_table = 'users_userinterest'