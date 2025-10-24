import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from users.models import User, UserSkill, UserInterest


class MLMatcher:
    def __init__(self):
        self.skill_vectorizer = TfidfVectorizer()
        self.interest_vectorizer = TfidfVectorizer()

    def calculate_compatibility(self, user1, user2, context='friendship'):

        skill_similarity = self._calculate_skill_similarity(user1, user2)
        interest_similarity = self._calculate_interest_similarity(user1, user2)
        goal_similarity = self._calculate_goal_similarity(user1, user2, context)
        location_similarity = self._calculate_location_similarity(user1, user2)

        weights = self._get_weights_for_context(context)

        total_score = (
                skill_similarity * weights['skill'] +
                interest_similarity * weights['interest'] +
                goal_similarity * weights['goal'] +
                location_similarity * weights['location']
        )

        return {
            'total_score': total_score,
            'skill_score': skill_similarity,
            'interest_score': interest_similarity,
            'goal_score': goal_similarity,
            'location_score': location_similarity
        }

    def _calculate_skill_similarity(self, user1, user2):
        skills1 = " ".join([skill.name for skill in user1.skills.all()])
        skills2 = " ".join([skill.name for skill in user2.skills.all()])

        if not skills1.strip() or not skills2.strip():
            return 0.0

        try:
            vectors = self.skill_vectorizer.fit_transform([skills1, skills2])
            return cosine_similarity(vectors[0:1], vectors[1:2])[0][0]
        except:
            return 0.0

    def _calculate_interest_similarity(self, user1, user2):
        interests1 = " ".join([interest.name for interest in user1.interests.all()])
        interests2 = " ".join([interest.name for interest in user2.interests.all()])

        if not interests1.strip() or not interests2.strip():
            return 0.0

        try:
            vectors = self.interest_vectorizer.fit_transform([interests1, interests2])
            return cosine_similarity(vectors[0:1], vectors[1:2])[0][0]
        except:
            return 0.0

    def _calculate_goal_similarity(self, user1, user2, context):
        user1_goals = set(user1.interests.values_list('name', flat=True))
        user2_goals = set(user2.interests.values_list('name', flat=True))

        if context in user1_goals and context in user2_goals:
            return 1.0
        elif context in user1_goals or context in user2_goals:
            return 0.5
        return 0.0

    def _calculate_location_similarity(self, user1, user2):
        if user1.latitude and user1.longitude and user2.latitude and user2.longitude:
            if user1.location == user2.location:
                return 1.0
        return 0.5

    def _get_weights_for_context(self, context):
        weights_map = {
            'friendship': {'skill': 0.2, 'interest': 0.5, 'goal': 0.2, 'location': 0.1},
            'project': {'skill': 0.5, 'interest': 0.2, 'goal': 0.2, 'location': 0.1},
            'learning': {'skill': 0.3, 'interest': 0.4, 'goal': 0.2, 'location': 0.1},
            'mentoring': {'skill': 0.6, 'interest': 0.2, 'goal': 0.1, 'location': 0.1},
            'job': {'skill': 0.7, 'interest': 0.1, 'goal': 0.1, 'location': 0.1},
        }
        return weights_map.get(context, {'skill': 0.3, 'interest': 0.3, 'goal': 0.2, 'location': 0.2})

    def find_recommendations(self, user, context='friendship', limit=10):
        excluded_users = user.sent_matches.values_list('user_to_id', flat=True)
        potential_matches = User.objects.exclude(
            id__in=excluded_users
        ).exclude(
            id=user.id
        ).prefetch_related('skills', 'interests')[:200]

        recommendations = []

        for potential_match in potential_matches:
            scores = self.calculate_compatibility(user, potential_match, context)

            if scores['total_score'] > 0.3:
                recommendations.append({
                    'user': potential_match,
                    'scores': scores,
                    'reasons': self._get_match_reasons(user, potential_match, scores)
                })

        return sorted(recommendations, key=lambda x: x['scores']['total_score'], reverse=True)[:limit]

    def _get_match_reasons(self, user1, user2, scores):
        reasons = []
        if scores['skill_score'] > 0.6:
            reasons.append("Схожие навыки")
        if scores['interest_score'] > 0.6:
            reasons.append("Общие интересы")
        if scores['goal_score'] > 0.5:
            reasons.append("Совпадающие цели")
        return reasons