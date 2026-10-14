
const quizForm = document.getElementById("quizForm");
const resultBox = document.getElementById("result");
const continueBtn = document.getElementById("continueBtn");

// Correct answers for Questions 1–10
const correctAnswers = [0, 1, 2, 2, 0, 1, 2, 0, 1, 2];

quizForm.addEventListener("submit", function (event) {
    event.preventDefault();

    const formData = new FormData(quizForm);
    let score = 0;
    const unanswered = [];

    for (let i = 1; i <= correctAnswers.length; i++) {
        const answer = formData.get("q" + i);

        if (answer === null) {
            unanswered.push(i);
        } else if (Number(answer) === correctAnswers[i - 1]) {
            score++;
        }
    }

    if (unanswered.length > 0) {
        resultBox.className = "result show fail";
        resultBox.innerHTML = `
            <h3>Assessment Incomplete</h3>
            <p>Please answer all 10 questions before submitting.</p>
            <p>Questions remaining: ${unanswered.join(", ")}</p>
        `;
        continueBtn.classList.add("hidden");
        resultBox.scrollIntoView({ behavior: "smooth", block: "center" });
        return;
    }

    const passed = score >= 7;
    const percentage = score * 10;

    resultBox.className = "result show " + (passed ? "pass" : "fail");

    if (passed) {
        resultBox.innerHTML = `
            <h3>🎉 Final Assessment Passed!</h3>
            <p>Your score: <strong>${score}/10 (${percentage}%)</strong></p>
            <p>You have completed the final lesson's assessment.</p>
            <p>Continue to the lessons page to review your learning.</p>
        `;

        continueBtn.classList.remove("hidden");
    } else {
        resultBox.innerHTML = `
            <h3>Keep Learning!</h3>
            <p>Your score: <strong>${score}/10 (${percentage}%)</strong></p>
            <p>You need at least 7 correct answers to pass.</p>
            <p>Review the lesson topics and try the assessment again.</p>
        `;

        continueBtn.classList.add("hidden");
    }

    resultBox.scrollIntoView({ behavior: "smooth", block: "center" });
});

continueBtn.addEventListener("click", function () {
    window.location.href = "../lessons.html";
});
