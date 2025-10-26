from celery import shared_task
from .services import AdvancedMLMatcher
from django.contrib.auth import get_user_model


@shared_task
def update_recommendations_for_user(user_id):
    User = get_user_model()
    try:
        user = User.objects.get(id=user_id)
        matcher = AdvancedMLMatcher()

        # Генерируем рекомендации для всех контекстов
        for context in ['friendship', 'project', 'learning', 'mentoring', 'job']:
            recommendations = matcher.find_recommendations(user, context, limit=20)
            # Сохраняем в кэш или БД
            # ...

    except User.DoesNotExist:
        pass


@shared_task
def retrain_models():
    matcher = AdvancedMLMatcher()
    matcher._build_feature_cache()