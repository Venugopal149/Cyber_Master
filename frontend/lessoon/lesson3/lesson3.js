document.addEventListener("DOMContentLoaded", function () {
    const answers = [0, 1, 2, 1, 1, 0, 1, 1, 2, 1];
    const totalQuestions = answers.length;
    const passingScore = 7;

    const form = document.getElementById("quizForm");
    const result = document.getElementById("result");
    const progressBar = document.getElementById("progressBar");
    const progressText = document.getElementById("progressText");
    const checkBtn = document.getElementById("checkBtn");
    const resetBtn = document.getElementById("resetBtn");
    const continueBtn = document.getElementById("continueBtn");

    if (!form || !result || !checkBtn || !resetBtn) {
        console.error("Lesson 3: Required HTML elements are missing.");
        return;
    }

    let quizPassed = false;

    function updateProgress(percent, text) {
        if (progressBar) {
            progressBar.style.width = percent + "%";
        }

        if (progressText) {
            progressText.textContent = text;
        }
    }

    function showFeedback(index, message, type) {
        const feedback = document.getElementById("f" + index);

        if (!feedback) return;

        feedback.textContent = message;
        feedback.className = "feedback";

        if (type) {
            feedback.classList.add(type);
        }
    }

    function checkAnswers() {
        let score = 0;
        let answered = 0;

        answers.forEach(function (correctAnswer, index) {
            const selected = form.querySelector(
                'input[name="q' + index + '"]:checked'
            );

            if (!selected) {
                showFeedback(
                    index,
                    "Please answer this question.",
                    "wrong"
                );
                return;
            }

            answered++;

            if (Number(selected.value) === correctAnswer) {
                score++;

                showFeedback(
                    index,
                    "Correct! Well done.",
                    "correct"
                );
            } else {
                showFeedback(
                    index,
                    "Incorrect. Review the lesson and try again.",
                    "wrong"
                );
            }
        });

        result.style.display = "block";
        result.className = "";

        if (answered < totalQuestions) {
            result.textContent =
                "You answered " + answered + " out of 10 questions. " +
                "Please answer every question before checking your final score.";

            result.classList.add("failure");
            result.scrollIntoView({
                behavior: "smooth",
                block: "nearest"
            });

            return;
        }

        quizPassed = score >= passingScore;

        if (quizPassed) {
            result.classList.add("success");

            result.innerHTML =
                "<strong>QUIZ PASSED!</strong><br>" +
                "Your score: " + score + "/10<br>" +
                "Excellent work! You can continue to Lesson 4.";

            updateProgress(100, "100% Complete");

            try {
                sessionStorage.setItem(
                    "cyberMasterLesson3Passed",
                    "true"
                );
            } catch (error) {
                console.warn("Session storage is unavailable.");
            }
        } else {
            result.classList.add("failure");

            result.innerHTML =
                "<strong>KEEP PRACTISING!</strong><br>" +
                "Your score: " + score + "/10<br>" +
                "You need at least 7/10 to pass. Review the lesson and try again.";

            updateProgress(
                score * 10,
                "Quiz Score: " + score * 10 + "%"
            );

            try {
                sessionStorage.removeItem(
                    "cyberMasterLesson3Passed"
                );
            } catch (error) {
                console.warn("Session storage is unavailable.");
            }
        }

        result.scrollIntoView({
            behavior: "smooth",
            block: "nearest"
        });
    }

    function resetQuiz() {
        form.reset();

        answers.forEach(function (_, index) {
            showFeedback(index, "", "");
        });

        result.style.display = "none";
        result.className = "";
        result.textContent = "";

        quizPassed = false;

        updateProgress(0, "0% Complete");

        try {
            sessionStorage.removeItem(
                "cyberMasterLesson3Passed"
            );
        } catch (error) {
            console.warn("Session storage is unavailable.");
        }
    }

    checkBtn.addEventListener("click", checkAnswers);
    resetBtn.addEventListener("click", resetQuiz);

    if (continueBtn) {
        continueBtn.addEventListener("click", function (event) {
            let passed = quizPassed;

            try {
                passed =
                    passed ||
                    sessionStorage.getItem(
                        "cyberMasterLesson3Passed"
                    ) === "true";
            } catch (error) {
                // Use the current quiz result if storage is unavailable.
            }

            if (!passed) {
                event.preventDefault();

                alert(
                    "Please pass the Lesson 3 quiz with at least 7/10 before continuing."
                );

                document.getElementById("quiz").scrollIntoView({
                    behavior: "smooth",
                    block: "start"
                });
            }
        });
    }
});