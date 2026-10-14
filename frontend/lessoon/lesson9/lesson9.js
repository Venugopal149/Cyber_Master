"use strict";

document.addEventListener("DOMContentLoaded", () => {
    const quizForm = document.getElementById("quizForm");
    const result = document.getElementById("result");
    const resetBtn = document.getElementById("resetBtn");
    const continueBtn = document.getElementById("continueBtn");

    if (!quizForm || !result || !resetBtn || !continueBtn) {
        console.error("Lesson 9 quiz elements are missing.");
        return;
    }

    // Correct option values for questions 1 to 10
    const answers = [0, 1, 2, 0, 1, 2, 0, 2, 1, 0];
    const passingScore = 7;

    quizForm.addEventListener("submit", (event) => {
        event.preventDefault();

        let score = 0;
        const unanswered = [];

        for (let i = 0; i < answers.length; i++) {
            const selected = quizForm.querySelector(
                `input[name="q${i + 1}"]:checked`
            );

            if (!selected) {
                unanswered.push(i + 1);
            } else if (Number(selected.value) === answers[i]) {
                score++;
            }
        }

        if (unanswered.length > 0) {
            result.className = "result show fail";
            result.textContent =
                `Please answer all 10 questions.\n` +
                `Unanswered questions: ${unanswered.join(", ")}`;

            continueBtn.hidden = true;
            result.scrollIntoView({
                behavior: "smooth",
                block: "center"
            });
            return;
        }

        const percentage = Math.round(
            (score / answers.length) * 100
        );

        const passed = score >= passingScore;

        result.className = passed
            ? "result show pass"
            : "result show fail";

        if (passed) {
            result.textContent =
                `🎉 Lesson 9 Quiz Passed!\n` +
                `Your score: ${score}/10 (${percentage}%).\n` +
                `Excellent work! You understand the basics of incident response.\n` +
                `Click Complete Lesson 9 to continue.`;
        } else {
            result.textContent =
                `Keep Learning!\n` +
                `Your score: ${score}/10 (${percentage}%).\n` +
                `You need at least 7/10 to pass.\n` +
                `Review the topics and try again.`;
        }

        continueBtn.hidden = !passed;

        result.scrollIntoView({
            behavior: "smooth",
            block: "center"
        });
    });

    resetBtn.addEventListener("click", () => {
        result.className = "result";
        result.textContent = "";
        continueBtn.hidden = true;
    });

    continueBtn.addEventListener("click", () => {
        window.location.href = "../lesson10/lesson10.html";
    });
});
