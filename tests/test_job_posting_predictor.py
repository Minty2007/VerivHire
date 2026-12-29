
import unittest

from ml.predict_job_posting import JobPostingPredictor


class TestJobPostingPredictor(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.predictor = JobPostingPredictor()

    def test_model_is_loaded(self):

        self.assertIsNotNone(
            self.predictor.model
        )

    def test_legitimate_prediction_returns_result(self):

        text = """
        Software Engineering Internship.
        Apply through our official company careers portal.
        No application fee is required.
        """

        result = self.predictor.predict_job_posting(text)

        self.assertIn(
            result["prediction"],
            ["LEGITIMATE", "FRAUDULENT"]
        )

        self.assertEqual(
            result["model_status"],
            "available"
        )

    def test_fraud_prediction_returns_result(self):

        text = """
        Work from home and earn Rs 15000 per day.
        Pay a registration fee to secure your position.
        No interview required.
        """

        result = self.predictor.predict_job_posting(text)

        self.assertIn(
            result["prediction"],
            ["LEGITIMATE", "FRAUDULENT"]
        )

    def test_probabilities_are_valid(self):

        text = """
        Marketing internship at a reputed company.
        """

        result = self.predictor.predict_job_posting(text)

        fraud = result["fraud_probability"]
        legitimate = result["legitimate_probability"]

        self.assertGreaterEqual(fraud, 0)
        self.assertLessEqual(fraud, 1)

        self.assertGreaterEqual(legitimate, 0)
        self.assertLessEqual(legitimate, 1)

        self.assertAlmostEqual(
            fraud + legitimate,
            1.0,
            places=3
        )

    def test_prediction_matches_threshold(self):

        text = """
        Work from home internship with registration fee.
        """

        result = self.predictor.predict_job_posting(text)

        if result["fraud_probability"] >= self.predictor.threshold:

            self.assertEqual(
                result["prediction"],
                "FRAUDULENT"
            )

        else:

            self.assertEqual(
                result["prediction"],
                "LEGITIMATE"
            )

    def test_empty_input_raises_error(self):

        with self.assertRaises(ValueError):

            self.predictor.predict_job_posting("")

    def test_whitespace_input_raises_error(self):

        with self.assertRaises(ValueError):

            self.predictor.predict_job_posting("   ")

    def test_invalid_input_type_raises_error(self):

        with self.assertRaises(TypeError):

            self.predictor.predict_job_posting(12345)


if __name__ == "__main__":

    unittest.main(verbosity=2)

