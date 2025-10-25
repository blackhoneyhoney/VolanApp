import random
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from users.models import Role, UserSkill, UserInterest

User = get_user_model()


class Command(BaseCommand):
    help = 'Создает тестовые данные для ML testing'

    def handle(self, *args, **options):
        self.stdout.write('Создание тестовых данных...')

        # Создаем роли если их нет
        roles_data = [
            {'name': 'student', 'description': 'Студент'},
            {'name': 'professional', 'description': 'Профессионал'},
            {'name': 'mentor', 'description': 'Ментор'},
            {'name': 'hobbyist', 'description': 'Энтузиаст'},
        ]

        roles = {}
        for role_data in roles_data:
            role, created = Role.objects.get_or_create(
                name=role_data['name'],
                defaults=role_data
            )
            roles[role.name] = role
            if created:
                self.stdout.write(f'Создана роль: {role.name}')

        # Навыки и интересы для тестирования
        skills_pool = [
            'Python', 'JavaScript', 'Machine Learning', 'Data Science',
            'Web Development', 'Mobile Development', 'UI/UX Design',
            'Project Management', 'Digital Marketing', 'Content Writing',
            'Graphic Design', 'Photography', 'Video Editing', 'Music Production',
            'React', 'Django', 'Node.js', 'SQL', 'MongoDB', 'Docker'
        ]

        interests_pool = [
            'programming', 'ai', 'startups', 'technology', 'science',
            'art', 'music', 'sports', 'travel', 'photography',
            'reading', 'gaming', 'cooking', 'fitness', 'yoga',
            'blockchain', 'cybersecurity', 'robotics', 'VR/AR'
        ]

        locations = ['Almaty', 'Nur-Sultan', 'Shymkent', 'Karaganda', 'Aktobe']
        first_names = ['Alex', 'Maria', 'John', 'Anna', 'David', 'Sarah', 'Mike', 'Emma', 'Chris', 'Laura']
        last_names = ['Smith', 'Johnson', 'Brown', 'Davis', 'Wilson', 'Taylor', 'Clark', 'Lewis', 'Lee', 'Walker']

        # Создаем тестовых пользователей
        users = []
        for i in range(50):
            try:
                # Создаем пользователя с username
                user = User.objects.create_user(
                    email=f'user{i}@test.com',
                    username=f'user{i}',  # Добавляем username
                    password='testpass123',
                    first_name=random.choice(first_names),
                    last_name=random.choice(last_names),
                    sex=random.choice(['male', 'female']),
                    role=random.choice(list(roles.values())),
                    location=random.choice(locations),
                    is_verified=random.choice([True, False])
                )
                users.append(user)

                # Добавляем навыки
                user_skills = random.sample(skills_pool, random.randint(2, 6))
                for skill_name in user_skills:
                    UserSkill.objects.create(
                        user=user,
                        name=skill_name,
                        level=random.choice(['beginner', 'intermediate', 'expert']),
                        category='technology'
                    )

                # Добавляем интересы
                user_interests = random.sample(interests_pool, random.randint(3, 8))
                for interest_name in user_interests:
                    UserInterest.objects.create(
                        user=user,
                        name=interest_name,
                        category=random.choice(['technology', 'hobby', 'lifestyle'])
                    )

                self.stdout.write(f'Создан пользователь: {user.email}')

            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'Ошибка при создании пользователя {i}: {str(e)}')
                )

        self.stdout.write(
            self.style.SUCCESS(f'Успешно создано {len(users)} тестовых пользователей')
        )

        # Создаем несколько тестовых matches
        self.stdout.write('Создание тестовых matches...')
        from matching.services import MLMatcher
        matcher = MLMatcher()

        match_count = 0
        for i in range(min(10, len(users))):
            user_from = users[i]
            for j in range(i + 1, min(i + 6, len(users))):
                user_to = users[j]

                scores = matcher.calculate_compatibility(user_from, user_to, 'friendship')

                from matching.models import Match
                match, created = Match.objects.get_or_create(
                    user_from=user_from,
                    user_to=user_to,
                    match_context='friendship',
                    defaults={
                        'match_score': scores['total_score'],
                        'skill_match_score': scores['skill_score'],
                        'interest_match_score': scores['interest_score'],
                        'goal_match_score': scores['goal_score'],
                        'location_match_score': scores['location_score'],
                    }
                )
                if created:
                    match_count += 1

        self.stdout.write(
            self.style.SUCCESS(f'Создано {match_count} тестовых matches')
        )