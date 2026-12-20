"""Recreate assignment transcripts using the actual Watson endpoint.

Run inside the IBM lab if Watson is not accessible from your own network.
This script never injects test scores or mocks the Watson responses.
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse
import subprocess
import sys

CASES = (
    ("2b_application_creation.txt",
     "from EmotionDetection.emotion_detection import emotion_detector",
     "I love this new technology.", "joy"),
    ("3b_formatted_output_test.txt",
     "from EmotionDetection.emotion_detection import emotion_detector",
     "I am so happy I am doing this", "joy"),
    ("4b_packaging_test.txt",
     "from EmotionDetection import emotion_detector",
     "I hate working long hours", "anger"),
)


def capture(case, evidence):
    """Save genuine interactive-python output, including failures."""
    filename, import_line, statement, expected = case
    commands = (
        import_line + "\n"
        + f"emotion_detector({statement!r})\n"
        + "exit()\n"
    )
    run = subprocess.run(
        [sys.executable, "-i"], input=commands, text=True,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False,
        cwd=Path(__file__).resolve().parent,
    )
    output = "$ python3\n" + run.stdout
    # The interactive interpreter prints the supplied commands in a real TTY;
    # a pipe does not echo them. Record the input in the transcript separately.
    output += "\nCommands supplied to interpreter:\n" + commands
    (evidence / filename).write_text(output, encoding="utf-8")
    successful = ("Traceback" not in output
                  and f"'dominant_emotion': '{expected}'" in output)
    return filename, successful


def main():
    """Generate live transcripts and, if reachable, live integration results."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="../evidence")
    args = parser.parse_args()
    evidence = Path(args.output).resolve()
    evidence.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=3) as executor:
        results = list(executor.map(lambda case: capture(case, evidence), CASES))
    for name, success in results:
        print(name, "PASS" if success else "BLOCKED/UNEXPECTED RESULT")
    if not all(success for _, success in results):
        print("Live Watson evidence incomplete. Run again inside the IBM lab.")
        return 1
    run = subprocess.run(
        [sys.executable, "-m", "unittest", "-v", "test_watson_live"],
        text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        check=False, cwd=Path(__file__).resolve().parent,
    )
    (evidence / "live_watson_test_results.txt").write_text(
        "$ python3 -m unittest -v test_watson_live\n" + run.stdout,
        encoding="utf-8",
    )
    print(run.stdout)
    return run.returncode


if __name__ == "__main__":
    sys.exit(main())
