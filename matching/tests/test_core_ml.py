# matching/test_core_ml.py
import unittest
import sys
import os

# Добавляем путь к проекту
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from matching.tests.ml_core import CoreMLMatcher


class TestCoreML(unittest.TestCase):
    """Изолированные тесты ML ядра"""

    def setUp(self):
        self.matcher = CoreMLMatcher()

    def test_initialization(self):
        """Тест инициализации"""
        self.assertIsNotNone(self.matcher.skill_vectorizer)
        self.assertIsNotNone(self.matcher.interest_vectorizer)
        print("✓ Core ML инициализирован")

    def test_text_similarity_identical(self):
        """Тест схожести идентичного текста"""
        similarity = self.matcher.calculate_text_similarity(
            "python programming",
            "python programming",
            self.matcher.skill_vectorizer
        )
        self.assertAlmostEqual(similarity, 1.0, places=1)
        print(f"✓ Identical text similarity: {similarity:.2f}")

    def test_text_similarity_different(self):
        """Тест схожести разного текста"""
        similarity = self.matcher.calculate_text_similarity(
            "python machine learning",
            "cooking baking recipes",
            self.matcher.skill_vectorizer
        )
        self.assertLess(similarity, 0.3)
        print(f"✓ Different text similarity: {similarity:.2f}")

    def test_text_similarity_partial(self):
        """Тест частичной схожести"""
        similarity = self.matcher.calculate_text_similarity(
            "python javascript web development",
            "python programming coding",
            self.matcher.skill_vectorizer
        )
        self.assertGreater(similarity, 0.1)
        self.assertLess(similarity, 1.0)
        print(f"✓ Partial text similarity: {similarity:.2f}")

    def test_weights_calculation(self):
        """Тест расчета весов"""
        contexts = ['friendship', 'project', 'learning', 'mentoring', 'job']

        for context in contexts:
            weights = self.matcher.get_weights_for_context(context)
            self.assertEqual(len(weights), 4)
            self.assertIn('skill', weights)
            self.assertIn('interest', weights)
            self.assertIn('goal', weights)
            self.assertIn('location', weights)

            # Проверяем что сумма весов ≈ 1.0
            total = sum(weights.values())
            self.assertAlmostEqual(total, 1.0, places=2)
            print(f"✓ Weights for {context}: {weights} (sum: {total:.2f})")

    def test_edge_cases(self):
        """Тест граничных случаев"""
        # Пустые строки
        similarity = self.matcher.calculate_text_similarity(
            "",
            "python programming",
            self.matcher.skill_vectorizer
        )
        self.assertEqual(similarity, 0.0)

        # Специальные символы
        similarity = self.matcher.calculate_text_similarity(
            "python@3.8 django#framework",
            "python 3.8 django framework",
            self.matcher.skill_vectorizer
        )
        self.assertGreaterEqual(similarity, 0.0)
        print(f"✓ Edge cases passed")


if __name__ == '__main__':
    # Запуск тестов с подробным выводом
    unittest.main(verbosity=2)