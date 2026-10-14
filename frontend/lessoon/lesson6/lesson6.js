document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("quizForm");
    const result = document.getElementById("result");
    const checkBtn = document.getElementById("checkBtn");
    const resetBtn = document.getElementById("resetBtn");
    const continueBtn = document.getElementById("continueBtn");

    const answers = [0, 1, 2, 0, 2, 1, 1, 2, 0, 1];

    const explanations = [
        "Web security protects websites, applications, servers, and their data.",
        "HTTPS uses TLS to protect communication between a browser and a server.",
        "Parameterized queries separate user input from SQL instructions.",
        "Authentication verifies a user's identity.",
        "XSS involves unsafe handling of content that can lead to script execution in a browser.",
        "CSRF tricks a browser into making an unwanted request to a website.",
        "The server must check permissions before allowing sensitive actions.",
        "Suitable password hashing helps protect stored passwords.",
        "Always get permission before testing a real website.",
        "Least privilege means giving users only the access required for their tasks."
    ];

    const lessonKey = "cyberMasterLesson6Passed";

    function clearResult() {
        result.className = "result";
        result.textContent = "";
        continueBtn.hidden = true;
    }

    function gradeQuiz(event) {
        event.preventDefault();
        clearResult();

        let score = 0;
        let unanswered = [];
        let feedback = [];

        for (let i = 0; i < answers.length; i++) {
            const selected = form.querySelector(
                `input[name="q${i}"]:checked`
            );

            if (!selected) {
                unanswered.push(i + 1);
                continue;
            }

            if (Number(selected.value) === answers[i]) {
                score++;
            } else {
                feedback.push(
                    `Question ${i + 1}: ${explanations[i]}`
                );
            }
        }

        if (unanswered.length > 0) {
            result.className = "result show fail";
            result.textContent =
                `Please answer all 10 questions.\n` +
                `Unanswered questions: ${unanswered.join(", ")}`;

            const firstMissing = form.querySelector(
                `input[name="q${unanswered[0] - 1}"]`
            );

            if (firstMissing) {
                firstMissing.focus();
            }

            return;
        }

        result.className = "result show";
        result.textContent = `Your Score: ${score}/10`;

        if (score >= 7) {
            result.classList.add("pass");
            result.textContent +=
                "\nExcellent! You passed Lesson 6: Web Security." +
                "\nYou can now continue to Lesson 7.";

            sessionStorage.setItem(lessonKey, "true");
            continueBtn.hidden = false;
        } else {
            result.classList.add("fail");
            result.textContent +=
                "\nYou need at least 7 correct answers to pass." +
                "\nReview these topics and try again:\n\n" +
                (feedback.length
                    ? feedback.join("\n\n")
                    : "Review the lesson and retry the quiz.");

            sessionStorage.removeItem(lessonKey);
            continueBtn.hidden = true;
        }

        result.scrollIntoView({
            behavior: "smooth",
            block: "nearest"
        });
    }

    form.addEventListener("submit", gradeQuiz);

    resetBtn.addEventListener("click", () => {
        form.reset();
        clearResult();
        sessionStorage.removeItem(lessonKey);

        form.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });
    });

    continueBtn.addEventListener("click", () => {
        if (sessionStorage.getItem(lessonKey) !== "true") {
            alert("Please pass the quiz before continuing.");
            return;
        }

        window.location.href = "../lesson7/lesson7.html";
    });

    // Update the reading progress indicator, if the page has one.
    function updateReadingProgress() {
        const bar = document.getElementById("progressBar");

        if (!bar) return;

        const scrollable =
            document.documentElement.scrollHeight - window.innerHeight;

        const percentage = scrollable > 0
            ? (window.scrollY / scrollable) * 100
            : 0;

        bar.style.width = `${Math.min(100, percentage)}%`;
    }

    window.addEventListener("scroll", updateReadingProgress);
    updateReadingProgress();
});
