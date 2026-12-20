# Final project — Emotion Detector

IBM's Emotion Detector project for the Developing AI Applications with Python
and Flask course. A Python package calls the Watson NLP emotion prediction
endpoint, extracts anger, disgust, fear, joy and sadness scores, and finds the
dominant emotion. Flask provides the web interface and handles invalid inputs.

## Setup

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python3 server.py
```

Open http://127.0.0.1:5000 in a browser. Non-empty text is sent to IBM Watson;
blank text produces the required invalid-text message. No scores are invented
when the service is unavailable.

## Testing

```sh
python3 -m unittest -v test_emotion_detection
pylint server.py
```

The deterministic unit tests mock Watson responses to check parsing, dominant
emotion selection and error handling. For actual model predictions and the
five required live tests in the IBM lab:

```sh
python3 -m unittest -v test_watson_live
```

If the public network denies access to the Skills Network Watson endpoint,
run the live tests from the course's IBM Skills Network lab. Set
WATSON_EMOTION_URL only if your course provides an alternative compatible
endpoint.
