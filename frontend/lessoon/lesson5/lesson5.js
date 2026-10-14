
document.addEventListener("DOMContentLoaded", () => {
    const quizForm = document.getElementById("quizForm");
    const checkBtn = document.getElementById("checkBtn");
    const resetBtn = document.getElementById("resetBtn");
    const result = document.getElementById("result");
    const continueBtn = document.getElementById("continueBtn");
    const progressBar = document.getElementById("progressBar");

    // Correct answer values for questions 1 to 10.
    const answers = [0, 1, 2, 1, 0, 2, 1, 1, 0, 2];

    const explanations = [
        "Network security protects networks, connected devices, and information.",
        "A router forwards traffic between different networks.",
        "The OSI model contains seven conceptual layers.",
        "A firewall filters network traffic according to security rules.",
        "HTTPS uses TLS to protect web communication.",
        "DNS helps resolve domain names into network information.",
        "An IDS detects suspicious activity and raises alerts.",
        "Strong credentials and modern Wi-Fi security help protect wireless networks.",
        "Network segmentation divides a network into sections with controlled communication.",
        "Suspicious network activity should be reported to the authorized IT or security team."
    ];

    const lessonKey = "cyberMasterLesson5Passed";

    function isPassed() {
        return sessionStorage.getItem(lessonKey) === "true";
    }

    function updateContinueButton() {
        if (isPassed()) {
            continueBtn.classList.remove("locked");
            continueBtn.setAttribute("aria-disabled", "false");
            continueBtn.title = "Continue to Lesson 6";
        } else {
            continueBtn.classList.add("locked");
            continueBtn.setAttribute("aria-disabled", "true");
            continueBtn.title = "Pass the quiz to unlock Lesson 6";
        }
    }

    updateContinueButton();

    continueBtn.addEventListener("click", event => {
        if (!isPassed()) {
            event.preventDefault();

            result.className = "result show fail";
            result.innerHTML = `
                <h3>Lesson 6 is locked</h3>
                <p>Answer all 10 questions and score at least 7/10 to continue.</p>
            `;

            result.scrollIntoView({
                behavior: "smooth",
                block: "center"
            });
        }
    });

    checkBtn.addEventListener("click", () => {
        let score = 0;
        const unanswered = [];
        const incorrect = [];

        for (let i = 0; i < answers.length; i++) {
            const selected = quizForm.querySelector(
                `input[name="q${i}"]:checked`
            );

            if (!selected) {
                unanswered.push(i + 1);
            } else if (Number(selected.value) === answers[i]) {
                score++;
            } else {
                incorrect.push(i);
            }
        }

        if (unanswered.length > 0) {
            result.className = "result show fail";
            result.innerHTML = `
                <h3>Complete the Quiz First</h3>
                <p>Questions not answered: ${unanswered.join(", ")}.</p>
                <p>Answered: ${10 - unanswered.length}/10.</p>
            `;

            result.scrollIntoView({
                behavior: "smooth",
                block: "center"
            });
            return;
        }

        const passed = score >= 7;

        if (passed) {
            sessionStorage.setItem(lessonKey, "true");
        }

        let review = "";

        if (incorrect.length > 0) {
            review = `
                <h3>Review Your Answers</h3>
                <ul>
                    ${incorrect.map(i => `
                        <li>
                            <strong>Question ${i + 1}:</strong>
                            ${explanations[i]}
                        </li>
                    `).join("")}
                </ul>
            `;
        }

        result.className = `result show ${passed ? "pass" : "fail"}`;

        result.innerHTML = `
            <h3>
                ${passed
                    ? "🎉 Lesson 5 Quiz Passed!"
                    : "Keep Learning and Try Again"}
            </h3>

            <p>Your score: <strong>${score}/10</strong></p>
            <p>${score * 10}% correct</p>

            <p>
                ${passed
                    ? "Excellent! You have unlocked Lesson 6."
                    : "You need at least 7 correct answers. Review the lesson and try again."}
            </p>

            ${review}

            ${passed
                ? "<p><strong>You can now continue to Lesson 6.</strong></p>"
                : ""}
        `;

        updateContinueButton();

        result.scrollIntoView({
            behavior: "smooth",
            block: "center"
        });
    });

    resetBtn.addEventListener("click", () => {
        quizForm.reset();
        result.className = "result";
        result.innerHTML = "";
    });

    function updateProgress() {
        const totalHeight =
            document.documentElement.scrollHeight - window.innerHeight;

        const progress = totalHeight > 0
            ? (window.scrollY / totalHeight) * 100
            : 0;

        progressBar.style.width =
            `${Math.min(100, Math.max(0, progress))}%`;
    }

    window.addEventListener("scroll", updateProgress, {
        passive: true
    });

    window.addEventListener("resize", updateProgress);

    updateProgress();
});
