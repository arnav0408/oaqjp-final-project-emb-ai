"""Connect to the IBM Watson NLP emotion prediction service."""

import os

import requests

WATSON_URL = os.environ.get(
    "WATSON_EMOTION_URL",
    "https://sn-watson-emotion.labs.skills.network/v1/"
    "watson.runtime.nlp.v1/NlpService/EmotionPredict",
)
HEADERS = {
    "grpc-metadata-mm-model-id": "emotion_aggregated-workflow_lang_en_stock",
    "Content-Type": "application/json",
}
EMOTIONS = ("anger", "disgust", "fear", "joy", "sadness")


class EmotionServiceError(RuntimeError):
    """Raised when the Watson service cannot provide a valid response."""


def _invalid_output():
    """Return the required output shape for invalid input or HTTP 400."""
    return dict.fromkeys((*EMOTIONS, "dominant_emotion"), None)


def emotion_detector(text_to_analyze):
    """Return Watson's five emotion scores and the highest-scoring emotion."""
    if not isinstance(text_to_analyze, str) or not text_to_analyze.strip():
        return _invalid_output()

    payload = {"raw_document": {"text": text_to_analyze}}
    try:
        response = requests.post(
            WATSON_URL, json=payload, headers=HEADERS, timeout=20
        )
    except requests.RequestException as exc:
        raise EmotionServiceError("Watson NLP service is unavailable.") from exc

    # An HTTP 400 response indicates invalid text.
    if response.status_code == 400:
        return _invalid_output()
    if response.status_code != 200:
        raise EmotionServiceError(
            f"Watson NLP returned HTTP {response.status_code}."
        )

    try:
        emotion_scores = response.json()["emotionPredictions"][0]["emotion"]
        scores = {name: float(emotion_scores[name]) for name in EMOTIONS}
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        raise EmotionServiceError("Invalid Watson NLP response.") from exc

    scores["dominant_emotion"] = max(scores, key=scores.get)
    return scores
