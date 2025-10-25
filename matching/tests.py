# matching/tests.py
from django.test import TestCase
from django.contrib.auth import get_user_model
from users.models import Role, UserSkill, UserInterest
from matching.services import MLMatcher
from matching.models import Match

User = get_user_model()


class MLMatchingTests(TestCase):
    def setUp(self):
        """Настройка тестовых данных перед каждым тестом"""
        # Создаем роль если её нет
        self.role, created = Role.objects.get_or_create(
            name='student',
            defaults={'description': 'Test student role'}
        )

        # Создаем тестовых пользователей
        self.user1 = User.objects.create_user(
            email='user1@test.com',
            password='testpass123',
            first_name='John',
            last_name='Doe',
            role=self.role
        )

        self.user2 = User.objects.create_user(
            email='user2@test.com',
            password='testpass123',
            first_name='Jane',
            last_name='Smith',
            role=self.role
        )

        self.user3 = User.objects.create_user(
            email='user3@test.com',
            password='testpass123',
            first_name='Bob',
            last_name='Johnson',
            role=self.role
        )

    def test_skill_similarity_high(self):
        """Тест высокой схожести навыков"""
        # Добавляем одинаковые навыки
        UserSkill.objects.create(user=self.user1, name='Python', level='expert', category='programming')
        UserSkill.objects.create(user=self.user2, name='Python', level='intermediate', category='programming')
        UserSkill.objects.create(user=self.user1, name='JavaScript', level='intermediate', category='programming')
        UserSkill.objects.create(user=self.user2, name='JavaScript', level='beginner', category='programming')

        matcher = MLMatcher()
        scores = matcher.calculate_compatibility(self.user1, self.user2, 'project')

        print(f"\n=== ТЕСТ ВЫСОКОЙ СХОЖЕСТИ НАВЫКОВ ===")
        print(f"User1: {self.user1.email}")
        print(f"User2: {self.user2.email}")
        print(f"Skill score: {scores['skill_score']:.2f}")
        print(f"Total score: {scores['total_score']:.2f}")

        self.assertGreater(scores['skill_score'], 0.5)
        self.assertGreater(scores['total_score'], 0.3)

    def test_skill_similarity_low(self):
        """Тест низкой схожести навыков"""
        # Добавляем разные навыки
        UserSkill.objects.create(user=self.user1, name='Python', level='expert', category='programming')
        UserSkill.objects.create(user=self.user3, name='Photography', level='intermediate', category='art')

        matcher = MLMatcher()
        scores = matcher.calculate_compatibility(self.user1, self.user3, 'project')

        print(f"\n=== ТЕСТ НИЗКОЙ СХОЖЕСТИ НАВЫКОВ ===")
        print(f"User1: {self.user1.email} (Python)")
        print(f"User3: {self.user3.email} (Photography)")
        print(f"Skill score: {scores['skill_score']:.2f}")
        print(f"Total score: {scores['total_score']:.2f}")

        self.assertLess(scores['skill_score'], 0.3)

    def test_interest_similarity(self):
        """Тест схожести интересов"""
        UserInterest.objects.create(user=self.user1, name='programming', category='technology')
        UserInterest.objects.create(user=self.user2, name='programming', category='technology')
        UserInterest.objects.create(user=self.user1, name='ai', category='technology')
        UserInterest.objects.create(user=self.user2, name='ai', category='technology')

        matcher = MLMatcher()
        scores = matcher.calculate_compatibility(self.user1, self.user2, 'friendship')

        print(f"\n=== ТЕСТ СХОЖЕСТИ ИНТЕРЕСОВ ===")
        print(f"Interest score: {scores['interest_score']:.2f}")
        print(f"Total score: {scores['total_score']:.2f}")

        self.assertGreater(scores['interest_score'], 0.5)

    def test_recommendations(self):
        """Тест системы рекомендаций"""
        # Добавляем навыки для user1
        UserSkill.objects.create(user=self.user1, name='Python', level='expert')
        UserSkill.objects.create(user=self.user1, name='ML', level='intermediate')

        # Добавляем навыки для других пользователей
        UserSkill.objects.create(user=self.user2, name='Python', level='intermediate')
        UserSkill.objects.create(user=self.user3, name='Java', level='expert')

        matcher = MLMatcher()
        recommendations = matcher.find_recommendations(self.user1, 'project', 2)

        print(f"\n=== ТЕСТ РЕКОМЕНДАЦИЙ ===")
        print(f"Рекомендации для {self.user1.email}:")
        for i, rec in enumerate(recommendations, 1):
            print(f"{i}. {rec['user'].email}: {rec['scores']['total_score']:.2f}")

        self.assertLessEqual(len(recommendations), 2)

    def test_match_creation(self):
        """Тест создания записей в БД"""
        matcher = MLMatcher()
        recommendations = matcher.find_recommendations(self.user1, 'friendship', 1)

        # Проверяем, что matches сохранились в БД
        matches_count = Match.objects.filter(user_from=self.user1).count()

        print(f"\n=== ТЕСТ СОХРАНЕНИЯ В БД ===")
        print(f"Создано matches: {matches_count}")

        self.assertGreater(matches_count, 0)