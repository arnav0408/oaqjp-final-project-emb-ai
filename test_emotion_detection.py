"""Deterministic unit tests using explicitly mocked Watson responses."""
import unittest
from unittest.mock import Mock, patch

from EmotionDetection import EmotionServiceError, emotion_detector
from server import app

EMOTIONS = ("anger", "disgust", "fear", "joy", "sadness")
CASES = (
    ("I am glad this happened", "joy"),
    ("I am really mad about this", "anger"),
    ("I feel disgusted just hearing about this", "disgust"),
    ("I am so sad about this", "sadness"),
    ("I am really afraid that this will happen", "fear"),
)


class TestEmotionDetector(unittest.TestCase):
    """Validate the response parser and dominant-emotion selection."""

    def check_emotion(self, index):
        """Check the protocol with synthetic scores, not model predictions."""
        statement, expected = CASES[index]
        scores = dict.fromkeys(EMOTIONS, 0.01)
        scores[expected] = 0.96
        fake_response = Mock(status_code=200)
        fake_response.json.return_value = {
            "emotionPredictions": [{"emotion": scores}]
        }
        with patch("EmotionDetection.emotion_detection.requests.post",
                   return_value=fake_response) as post:
            result = emotion_detector(statement)
        self.assertEqual(result["dominant_emotion"], expected)
        self.assertEqual(set(result), {*EMOTIONS, "dominant_emotion"})
        self.assertEqual(result[expected], 0.96)
        self.assertEqual(post.call_args.kwargs["json"],
                         {"raw_document": {"text": statement}})

    def test_joy(self):
        self.check_emotion(0)

    def test_anger(self):
        self.check_emotion(1)

    def test_disgust(self):
        self.check_emotion(2)

    def test_sadness(self):
        self.check_emotion(3)

    def test_fear(self):
        self.check_emotion(4)


class TestErrorHandling(unittest.TestCase):
    """Check HTTP errors, blank input and the Flask response."""

    def test_http_400(self):
        with patch("EmotionDetection.emotion_detection.requests.post",
                   return_value=Mock(status_code=400)):
            result = emotion_detector("invalid")
        self.assertTrue(all(value is None for value in result.values()))

    def test_blank_input(self):
        with patch("EmotionDetection.emotion_detection.requests.post") as post:
            self.assertIsNone(emotion_detector("   ")["dominant_emotion"])
            post.assert_not_called()

    def test_http_403(self):
        with patch("EmotionDetection.emotion_detection.requests.post",
                   return_value=Mock(status_code=403)):
            with self.assertRaises(EmotionServiceError):
                emotion_detector("I am happy")

    def test_flask_blank(self):
        response = app.test_client().get("/emotionDetector?textToAnalyze=")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_data(as_text=True),
                         "Invalid text! Please try again!")

    def test_flask_unavailable(self):
        with patch("server.emotion_detector",
                   side_effect=EmotionServiceError("Unavailable")):
            response = app.test_client().get(
                "/emotionDetector?textToAnalyze=Hello"
            )
        self.assertEqual(response.status_code, 503)


if __name__ == "__main__":
    unittest.main(verbosity=2)
