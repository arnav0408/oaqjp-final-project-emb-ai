// Keep the original IBM interface; safely encode input and display all results.
const RunSentimentAnalysis = () => {
    const textToAnalyze = document.getElementById("textToAnalyze").value;
    const output = document.getElementById("system_response");
    output.textContent = "Analyzing...";
    const xhttp = new XMLHttpRequest();
    xhttp.onreadystatechange = function () {
        if (this.readyState === 4) {
            output.textContent = this.status === 0
                ? "Unable to connect. Please try again!"
                : this.responseText;
        }
    };
    xhttp.open("GET", "/emotionDetector?textToAnalyze=" +
        encodeURIComponent(textToAnalyze), true);
    xhttp.send();
};
