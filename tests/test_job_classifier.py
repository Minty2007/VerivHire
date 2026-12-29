
import unittest

from ml.inference.job_classifier import JobPostingClassifier


class TestJobPostingClassifier(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.classifier = JobPostingClassifier()

    def test_model_loaded(self):

        self.assertIsNotNone(self.classifier.model)

    def test_prediction_structure(self):

        result = self.classifier.predict(
            "Software Engineering Internship at a reputed company."
        )

        required_fields = [
            "prediction",
            "fraud_probability",
            "legitimate_probability",
            "threshold",
            "model",
            "model_status"
        ]

        for field in required_fields:
            self.assertIn(field, result)

    def test_probabilities_sum_to_one(self):

        result = self.classifier.predict(
            "Work from home internship with a registration fee."
        )

        total = (
            result["fraud_probability"]
            + result["legitimate_probability"]
        )

        self.assertAlmostEqual(total, 1.0, places=3)

    def test_prediction_matches_threshold(self):

        result = self.classifier.predict(
            "Remote internship with payment requirements."
        )

        expected = (
            "FRAUDULENT"
            if result["fraud_probability"] >= 0.50
            else "LEGITIMATE"
        )

        self.assertEqual(result["prediction"], expected)

    def test_empty_input(self):

        with self.assertRaises(ValueError):
            self.classifier.predict("")

    def test_invalid_input(self):

        with self.assertRaises(TypeError):
            self.classifier.predict(12345)


if __name__ == "__main__":
    unittest.main(verbosity=2)
