import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.neighbors import BallTree
import joblib
from django.db.models import Q
from users.models import User, UserSkill, UserInterest
import redis
import json


class AdvancedMLMatcher:
    def __init__(self):
        self.skill_vectorizer = TfidfVectorizer(max_features=1000)
        self.interest_vectorizer = TfidfVectorizer(max_features=1000)
        self.redis_client = redis.Redis(host='localhost', port=6379, db=0)
        self._build_feature_cache()

    def _build_feature_cache(self):
        cache_key = "user_features"
        if not self.redis_client.exists(cache_key):
            users = User.objects.prefetch_related('skills', 'interests')
            features = {}

            for user in users:
                features[user.id] = {
                    'skills': " ".join([s.name for s in user.skills.all()]),
                    'interests': " ".join([i.name for i in user.interests.all()]),
                    'location': user.location or "",
                    'goals': getattr(user, 'goals', '')
                }

            self.redis_client.set(cache_key, json.dumps(features))

    def _get_candidate_users(self, user, context, limit=1000):

        base_query = User.objects.exclude(id=user.id)

        # Контекстно-зависимая фильтрация
        if context == 'mentoring':
            # Для менторства ищем опытных пользователей
            candidates = base_query.filter(
                skills__level='expert'
            ).distinct()[:limit]
        elif context == 'learning':
            # Для обучения ишем терпеливых
            candidates = base_query.filter(
                Q(interests__name='teaching') | Q(interests__name='mentoring')
            )[:limit]
        else:
            # Общий случай - случайная выборка + по локации
            candidates = base_query.order_by('?')[:limit]

        return candidates

    def calculate_compatibility(self, user1, user2, context='friendship'):
        """Улучшенный расчет совместимости с кэшированием"""
        cache_key = f"compatibility:{user1.id}:{user2.id}:{context}"
        cached = self.redis_client.get(cache_key)

        if cached:
            return json.loads(cached)

        # Получаем фичи из кэша
        features = json.loads(self.redis_client.get("user_features"))
        user1_feats = features.get(user1.id, {})
        user2_feats = features.get(user2.id, {})

        skill_similarity = self._calculate_advanced_skill_similarity(
            user1_feats.get('skills', ''),
            user2_feats.get('skills', '')
        )

        interest_similarity = self._calculate_interest_similarity(
            user1_feats.get('interests', ''),
            user2_feats.get('interests', '')
        )

        goal_compatibility = self._calculate_goal_compatibility(user1, user2, context)
        location_similarity = self._calculate_location_similarity(user1, user2)
        behavior_similarity = self._calculate_behavior_similarity(user1, user2)

        weights = self._get_advanced_weights(context)

        total_score = (
                skill_similarity * weights['skill'] +
                interest_similarity * weights['interest'] +
                goal_compatibility * weights['goal'] +
                location_similarity * weights['location'] +
                behavior_similarity * weights['behavior']
        )

        result = {
            'total_score': total_score,
            'skill_score': skill_similarity,
            'interest_score': interest_similarity,
            'goal_score': goal_compatibility,
            'location_score': location_similarity,
            'behavior_score': behavior_similarity
        }


        self.redis_client.setex(cache_key, 3600, json.dumps(result))
        return result

    def _calculate_advanced_skill_similarity(self, skills1, skills2):
        """Улучшенное сравнение навыков с учетом уровней"""
        if not skills1.strip() or not skills2.strip():
            return 0.0

        try:

            vectors = self.skill_vectorizer.fit_transform([skills1, skills2])
            similarity = cosine_similarity(vectors[0:1], vectors[1:2])[0][0]


            skills1_set = set(skills1.split())
            skills2_set = set(skills2.split())
            exact_matches = len(skills1_set.intersection(skills2_set))

            if exact_matches > 0:
                similarity += exact_matches * 0.1

            return min(similarity, 1.0)
        except Exception as e:
            print(f"Error in skill similarity: {e}")
            return 0.0

    def _calculate_behavior_similarity(self, user1, user2):
        """Сравнение поведенческих паттернов"""
        # Можно добавить анализ:
        # - Активность в чатах
        # - Количество принятых мэтчей
        # - Время ответа на сообщения
        # Пока возвращаем базовое значение
        return 0.5

    def _get_advanced_weights(self, context):

        weights_map = {
            'friendship': {'skill': 0.15, 'interest': 0.4, 'goal': 0.2, 'location': 0.15, 'behavior': 0.1},
            'project': {'skill': 0.4, 'interest': 0.2, 'goal': 0.2, 'location': 0.1, 'behavior': 0.1},
            'learning': {'skill': 0.25, 'interest': 0.3, 'goal': 0.2, 'location': 0.15, 'behavior': 0.1},
            'mentoring': {'skill': 0.5, 'interest': 0.15, 'goal': 0.15, 'location': 0.1, 'behavior': 0.1},
            'job': {'skill': 0.6, 'interest': 0.1, 'goal': 0.15, 'location': 0.05, 'behavior': 0.1},
            'dating': {'skill': 0.1, 'interest': 0.5, 'goal': 0.2, 'location': 0.15, 'behavior': 0.05},
        }
        return weights_map.get(context, {'skill': 0.3, 'interest': 0.3, 'goal': 0.2, 'location': 0.1, 'behavior': 0.1})

    def find_recommendations(self, user, context='friendship', limit=10):
        try:

            candidates = self._get_candidate_users(user, context, limit=500)


            scored_candidates = []
            for candidate in candidates:
                scores = self.calculate_compatibility(user, candidate, context)

                if scores['total_score'] > 0.2:
                    scored_candidates.append({
                        'user': candidate,
                        'scores': scores,
                        'reasons': self._get_match_reasons(user, candidate, scores)
                    })

            # Шаг 3: Сортировка и возврат результатов
            scored_candidates.sort(key=lambda x: x['scores']['total_score'], reverse=True)

            return scored_candidates[:limit]

        except Exception as e:
            print(f"Error in recommendation engine: {e}")
            return []
