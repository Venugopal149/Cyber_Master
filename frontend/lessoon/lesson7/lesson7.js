document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("quizForm");
    const result = document.getElementById("result");
    const resetBtn = document.getElementById("resetBtn");
    const continueBtn = document.getElementById("continueBtn");

    // Correct option values for questions 1–10.
    const answers = [0, 1, 2, 0, 1, 2, 1, 0, 2, 1];

    const explanations = [
        "Encryption protects data confidentiality.",
        "Symmetric encryption uses the same secret key for encryption and decryption.",
        "SHA-256 produces a 256-bit hash digest.",
        "Base64 is encoding, not encryption.",
        "A private key must be protected from unauthorized access.",
        "Digital signatures help verify signed data and the corresponding signing key.",
        "Argon2id is a password-hashing algorithm.",
        "A certificate associates a public key with an identity or domain.",
        "A unique salt helps defend against precomputed password-hash attacks.",
        "Use trusted cryptographic libraries and protect your keys."
    ];

    const lessonKey = "cyberMasterLesson7Passed";

    function clearResult() {
        result.className = "result";
        result.textContent = "";
        continueBtn.hidden = true;
    }

    form.addEventListener("submit", (event) => {
        event.preventDefault();
        clearResult();

        let score = 0;
        const unanswered = [];
        const incorrect = [];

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
                incorrect.push(
                    `Question ${i + 1}: ${explanations[i]}`
                );
            }
        }

        if (unanswered.length > 0) {
            result.className = "result show fail";
            result.textContent =
                "Please answer all 10 questions.\n" +
                "Unanswered questions: " + unanswered.join(", ");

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
                "\nCongratulations! You passed Lesson 7: Cryptography." +
                "\nYou can continue to Lesson 8.";

            sessionStorage.setItem(lessonKey, "true");
            continueBtn.hidden = false;
        } else {
            result.classList.add("fail");
            result.textContent +=
                "\nYou need at least 7 correct answers to pass." +
                "\nReview these topics and try again:\n\n" +
                incorrect.join("\n\n");

            sessionStorage.removeItem(lessonKey);
            continueBtn.hidden = true;
        }

        result.scrollIntoView({
            behavior: "smooth",
            block: "nearest"
        });
    });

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

        window.location.href = "../lesson8/lesson8.html";
    });
});