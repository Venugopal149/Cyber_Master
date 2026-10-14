
document.addEventListener("DOMContentLoaded", () => {
    const quizForm = document.getElementById("quizForm");
    const checkBtn = document.getElementById("checkBtn");
    const resetBtn = document.getElementById("resetBtn");
    const result = document.getElementById("result");
    const continueBtn = document.getElementById("continueBtn");
    const progressBar = document.getElementById("progressBar");

    const answers = [0, 1, 2, 1, 1, 0, 1, 1, 2, 1];

    const explanations = [
        "Malware is software designed to perform harmful or unwanted actions.",
        "A virus can attach itself to a file or program.",
        "A Trojan pretends to be legitimate software.",
        "Ransomware may make files inaccessible and demand payment.",
        "Official software sources reduce the risk of fake downloads.",
        "Spyware can secretly collect information or monitor activity.",
        "Security updates help fix known software weaknesses.",
        "Separate backups can help restore files after an incident.",
        "Stop interacting with suspicious files and seek trusted technical help.",
        "Paying a ransom does not guarantee that files will be recovered."
    ];

    const lessonKey = "cyberMasterLesson4Passed";

    function isPassed() {
        return sessionStorage.getItem(lessonKey) === "true";
    }

    function updateContinueButton() {
        if (isPassed()) {
            continueBtn.classList.remove("locked");
            continueBtn.setAttribute("aria-disabled", "false");
            continueBtn.title = "Continue to Lesson 5";
        } else {
            continueBtn.classList.add("locked");
            continueBtn.setAttribute("aria-disabled", "true");
            continueBtn.title = "Pass the quiz to unlock Lesson 5";
        }
    }

    updateContinueButton();

    continueBtn.addEventListener("click", (event) => {
        if (!isPassed()) {
            event.preventDefault();
            result.className = "result show fail";
            result.innerHTML = `
                <h3>Lesson 5 is locked</h3>
                <p>Answer all 10 questions and score at least 7/10 to continue.</p>
            `;
            result.scrollIntoView({ behavior: "smooth", block: "center" });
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
                <h3>Complete the quiz first</h3>
                <p>You still need to answer question(s): ${unanswered.join(", ")}.</p>
                <p>Answered: ${10 - unanswered.length}/10</p>
            `;
            result.scrollIntoView({ behavior: "smooth", block: "center" });
            return;
        }

        const passed = score >= 7;

        if (passed) {
            sessionStorage.setItem(lessonKey, "true");
        }

        result.className = `result show ${passed ? "pass" : "fail"}`;

        let review = "";

        if (incorrect.length > 0) {
            review = `
                <h3>Review these answers</h3>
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

        result.innerHTML = `
            <h3>${passed ? "🎉 Lesson 4 Quiz Passed!" : "Keep Learning and Try Again"}</h3>
            <p>Your score: <strong>${score}/10</strong></p>
            <p>${Math.round(score * 10)}% correct</p>
            <p>
                ${passed
                    ? "Great work! Lesson 5 is now unlocked in this browser session."
                    : "You need at least 7 correct answers. Review the lesson and try again."}
            </p>
            ${review}
            ${passed
                ? '<p><strong>You can now continue to Lesson 5.</strong></p>'
                : ""}
        `;

        updateContinueButton();
        result.scrollIntoView({ behavior: "smooth", block: "center" });
    });

    resetBtn.addEventListener("click", () => {
        quizForm.reset();
        result.className = "result";
        result.innerHTML = "";
    });

    function updateProgress() {
        const scrollableHeight =
            document.documentElement.scrollHeight - window.innerHeight;

        const progress = scrollableHeight > 0
            ? (window.scrollY / scrollableHeight) * 100
            : 0;

        progressBar.style.width = `${Math.min(100, progress)}%`;
    }

    window.addEventListener("scroll", updateProgress, { passive: true });
    window.addEventListener("resize", updateProgress);
    updateProgress();
});
