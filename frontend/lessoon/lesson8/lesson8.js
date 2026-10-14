"use strict";

document.addEventListener("DOMContentLoaded", () => {
    const quizForm = document.getElementById("quizForm");
    const result = document.getElementById("result");
    const resetBtn = document.getElementById("resetBtn");
    const continueBtn = document.getElementById("continueBtn");

    if (!quizForm || !result || !resetBtn || !continueBtn) {
        console.error("Lesson 8 quiz elements are missing from lesson8.html.");
        return;
    }

    const answers = [0, 1, 2, 0, 1, 2, 1, 0, 2, 1];
    const totalQuestions = answers.length;
    const passingScore = 7;

    quizForm.addEventListener("submit", (event) => {
        event.preventDefault();

        let score = 0;
        let unanswered = [];

        for (let i = 0; i < totalQuestions; i++) {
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
            result.scrollIntoView({ behavior: "smooth", block: "center" });
            return;
        }

        const percentage = Math.round((score / totalQuestions) * 100);
        const passed = score >= passingScore;

        result.className = passed
            ? "result show pass"
            : "result show fail";

        result.textContent = passed
            ? `🎉 Quiz Passed!\nYour score: ${score}/${totalQuestions} (${percentage}%).\nYou have completed the Lesson 8 assessment.`
            : `Keep Learning!\nYour score: ${score}/${totalQuestions} (${percentage}%).\nYou need at least ${passingScore}/${totalQuestions} to pass. Review the lesson and try again.`;

        continueBtn.hidden = !passed;

        result.scrollIntoView({ behavior: "smooth", block: "center" });
    });

    resetBtn.addEventListener("click", () => {
        result.className = "result";
        result.textContent = "";
        continueBtn.hidden = true;
    });

    continueBtn.addEventListener("click", () => {
        window.location.href = "../lesson9/lesson9.html";
    });
});