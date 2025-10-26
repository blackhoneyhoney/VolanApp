from rest_framework import serializers
from django.contrib.auth import authenticate
from django.db import transaction
from .models import User, UserSkill, UserInterest, Role


class UserSkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserSkill
        fields = ['id', 'name', 'level', 'category', 'proficiency']


class UserInterestSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserInterest
        fields = ['id', 'name', 'category']


class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ['id', 'name', 'description']


class UserSerializer(serializers.ModelSerializer):
    skills = UserSkillSerializer(many=True, read_only=True)
    interests = UserInterestSerializer(many=True, read_only=True)
    role_info = RoleSerializer(source='role', read_only=True)

    class Meta:
        model = User
        fields = [
            'id', 'email', 'first_name', 'last_name', 'sex', 'birthday',
            'avatar', 'role', 'role_info', 'description', 'location',
            'is_verified', 'rating', 'experience', 'specialization',
            'skills', 'interests', 'date_joined'
        ]
        read_only_fields = ['id', 'email', 'date_joined', 'rating']


class UserProfileUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            'first_name', 'last_name', 'sex', 'birthday', 'avatar',
            'description', 'location', 'experience', 'specialization'
        ]
        extra_kwargs = {
            'avatar': {'required': False}
        }


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6, style={'input_type': 'password'})
    password_confirm = serializers.CharField(write_only=True, min_length=6, style={'input_type': 'password'})

    class Meta:
        model = User
        fields = ('email', 'password', 'password_confirm', 'first_name', 'last_name')

    def validate_email(self, value):
        """Проверяем что email уникальный"""
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Пользователь с таким email уже существует")
        return value

    def validate(self, data):
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError({"password_confirm": "Пароли не совпадают"})
        return data

    @transaction.atomic
    def create(self, validated_data):
        """Создаем пользователя"""
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')

        try:
            user = User.objects.create(
                username=validated_data['email'],  # username = email
                email=validated_data['email'],
                first_name=validated_data.get('first_name', ''),
                last_name=validated_data.get('last_name', ''),
                is_active=True
            )
            user.set_password(password)  # Хэшируем пароль
            user.save()
            return user
        except Exception as e:
            raise serializers.ValidationError(f"Ошибка создания пользователя: {str(e)}")


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(style={'input_type': 'password'})

    def validate(self, data):
        email = data.get('email')
        password = data.get('password')

        if not email or not password:
            raise serializers.ValidationError("Email и пароль обязательны")

        try:

            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise serializers.ValidationError("Неверный email или пароль")

        if not user.check_password(password):
            raise serializers.ValidationError("Неверный email или пароль")


        if not user.is_active:
            raise serializers.ValidationError("Аккаунт деактивирован")

        data['user'] = user
        return data