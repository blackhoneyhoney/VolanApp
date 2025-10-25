# matching/ml_core.py
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class CoreMLMatcher:
    """Изолированный ML матчер без Django зависимостей"""

    def __init__(self):
        self.skill_vectorizer = TfidfVectorizer()
        self.interest_vectorizer = TfidfVectorizer()

    def calculate_text_similarity(self, text1, text2, vectorizer):
        """Расчет схожести текста"""
        if not text1.strip() or not text2.strip():
            return 0.0

        try:
            vectors = vectorizer.fit_transform([text1, text2])
            return cosine_similarity(vectors[0:1], vectors[1:2])[0][0]
        except Exception:
            return 0.0

    def get_weights_for_context(self, context):
        """Получение весов для контекста"""
        weights_map = {
            'friendship': {'skill': 0.2, 'interest': 0.5, 'goal': 0.2, 'location': 0.1},
            'project': {'skill': 0.5, 'interest': 0.2, 'goal': 0.2, 'location': 0.1},
            'learning': {'skill': 0.3, 'interest': 0.4, 'goal': 0.2, 'location': 0.1},
            'mentoring': {'skill': 0.6, 'interest': 0.2, 'goal': 0.1, 'location': 0.1},
            'job': {'skill': 0.7, 'interest': 0.1, 'goal': 0.1, 'location': 0.1},
        }
        return weights_map.get(context, {'skill': 0.3, 'interest': 0.3, 'goal': 0.2, 'location': 0.2})