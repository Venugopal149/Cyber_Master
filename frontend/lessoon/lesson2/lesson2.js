
"use strict";

// CYBER MASTER — LESSON 2: PASSWORD SECURITY

const $ = (id) => document.getElementById(id);

const passwordInput = $("passwordInput");
const result = $("result");
const meterBar = $("meterBar");
const passwordTips = $("passwordTips");
const progressText = $("progressText");
const progressBar = $("progressBar");
const progressMessage = $("progressMessage");
const completeBtn = $("completeBtn");
const completionStatus = $("completionStatus");
const nextLessonLink = $("nextLessonLink");

let passwordChecked = false;
let quizFinished = false;
let quizPassed = false;
let quizScore = 0;
let questionIndex = 0;
let answered = false;
let lessonCompleted = false;

// PASSWORD CHECKER
// This is a simple educational indicator, not a real password audit.

function checkPassword() {
    const password = passwordInput.value;

    if (!password) {
        result.textContent = "Please enter a fictional sample password.";
        meterBar.style.width = "0%";
        passwordTips.textContent = "";
        passwordChecked = false;
        updateProgress();
        return;
    }

    const commonPasswords = [
        "123456",
        "12345678",
        "password",
        "qwerty",
        "admin123",
        "letmein",
        "iloveyou"
    ];

    const common = commonPasswords.includes(password.toLowerCase());

    let score = 0;
    const tips = [];

    if (password.length >= 12) {
        score++;
    } else {
        tips.push("Use a longer password or passphrase.");
    }

    if (/[a-z]/.test(password) && /[A-Z]/.test(password)) {
        score++;
    } else {
        tips.push("Consider a varied character mix where supported.");
    }

    if (/\d/.test(password)) {
        score++;
    } else {
        tips.push("Consider adding numbers if appropriate.");
    }

    if (/[^a-zA-Z0-9]/.test(password)) {
        score++;
    } else {
        tips.push("Consider symbols if supported by the service.");
    }

    if (common) {
        score = 0;
        tips.unshift("This is a common password. Do not use it.");
    }

    const percentage = score * 25;
    meterBar.style.width = percentage + "%";

    if (common || score <= 1) {
        meterBar.style.background = "#ff4d6d";
        result.textContent = "Weak characteristics — choose a longer, unique passphrase.";
    } else if (score <= 2) {
        meterBar.style.background = "#ffb347";
        result.textContent = "Some good characteristics, but consider improving length and uniqueness.";
    } else {
        meterBar.style.background = "#00ff88";
        result.textContent = "Good basic characteristics. This check cannot guarantee password security.";
    }

    passwordTips.innerHTML = "";

    if (tips.length) {
        const heading = document.createElement("p");
        heading.textContent = "Suggestions:";
        passwordTips.appendChild(heading);

        const list = document.createElement("ul");

        tips.forEach((tip) => {
            const item = document.createElement("li");
            item.textContent = tip;
            list.appendChild(item);
        });

        passwordTips.appendChild(list);
    } else {
        passwordTips.textContent =
            "Keep it unique, avoid personal information, and enable MFA.";
    }

    passwordChecked = true;
    updateProgress();
}

$("checkPasswordBtn").addEventListener("click", checkPassword);

$("togglePassword").addEventListener("click", () => {
    const isHidden = passwordInput.type === "password";
    passwordInput.type = isHidden ? "text" : "password";
    $("togglePassword").textContent = isHidden ? "HIDE" : "SHOW";
});

// Clear the displayed result if the sample changes.
passwordInput.addEventListener("input", () => {
    passwordChecked = false;
    result.textContent = "Check your new sample when ready.";
    meterBar.style.width = "0%";
    passwordTips.textContent = "";
    updateProgress();
});

// TEN-QUESTION MINI-QUIZ

const questions = [
    {
        question: "1. What is the main purpose of password security?",
        answers: [
            "Make websites load faster",
            "Protect accounts from unauthorized access",
            "Increase screen brightness",
            "Remove every computer virus"
        ],
        correct: 1,
        explanation: "Passwords help verify identity and protect access to accounts."
    },
    {
        question: "2. Which is the safest general password habit?",
        answers: [
            "Use the same password everywhere",
            "Use your birthday",
            "Use a unique, long password for each account",
            "Share passwords with friends"
        ],
        correct: 2,
        explanation: "Unique passwords help stop a leak on one service from exposing other accounts."
    },
    {
        question: "3. What is a brute-force attack?",
        answers: [
            "Trying many possible password combinations",
            "Updating a browser",
            "Encrypting a backup",
            "Creating a strong passphrase"
        ],
        correct: 0,
        explanation: "A brute-force attack tries many possible combinations."
    },
    {
        question: "4. What is credential stuffing?",
        answers: [
            "Creating a new email account",
            "Using a password manager",
            "Checking a file size",
            "Trying leaked login details on other services"
        ],
        correct: 3,
        explanation: "Credential stuffing takes advantage of passwords reused across services."
    },
    {
        question: "5. How should a secure website store user passwords?",
        answers: [
            "In a public text file",
            "As readable plain text",
            "Using a suitable password-hashing method with a unique salt",
            "Inside the website's page title"
        ],
        correct: 2,
        explanation: "Secure password storage uses a password-hashing algorithm and unique salts."
    },
    {
        question: "6. What does MFA add to account security?",
        answers: [
            "A second or additional verification factor",
            "A brighter display",
            "More storage space",
            "An automatic password share"
        ],
        correct: 0,
        explanation: "MFA uses more than one type of evidence to verify a user's identity."
    },
    {
        question: "7. What is the purpose of a password manager?",
        answers: [
            "Publish your passwords",
            "Store and help generate unique passwords",
            "Disable account security",
            "Make every password identical"
        ],
        correct: 1,
        explanation: "A reputable password manager helps store and generate unique passwords."
    },
    {
        question: "8. What should you do if an account password is leaked?",
        answers: [
            "Ignore the warning",
            "Post the password online",
            "Reuse it on more accounts",
            "Change it through the official service and secure affected accounts"
        ],
        correct: 3,
        explanation: "Change the compromised password and any reused copies, then review account activity."
    },
    {
        question: "9. What is phishing?",
        answers: [
            "A way to compress files",
            "A type of screen animation",
            "A trick that attempts to steal information by impersonation",
            "A safe password storage method"
        ],
        correct: 2,
        explanation: "Phishing tricks people into revealing information or visiting fraudulent pages."
    },
    {
        question: "10. Which is a good extra step to protect an important account?",
        answers: [
            "Enable MFA and review sign-in activity",
            "Use the password 123456",
            "Share recovery codes publicly",
            "Turn off all security alerts"
        ],
        correct: 0,
        explanation: "MFA and reviewing account activity can improve account protection."
    }
];

function loadQuestion() {
    answered = false;

    $("quizCounter").textContent =
        `QUESTION ${questionIndex + 1} OF ${questions.length}`;

    // Keep the score hidden until the quiz ends.
    $("quizPoints").textContent = "SCORE: HIDDEN";

    $("quizProgress").style.width =
        (questionIndex / questions.length) * 100 + "%";

    $("questionText").textContent = questions[questionIndex].question;
    $("quizFeedback").textContent = "";
    $("nextQuestion").hidden = true;
    $("quizFinal").hidden = true;
    $("restartQuiz").hidden = true;

    const answerArea = $("quizAnswers");
    answerArea.innerHTML = "";

    questions[questionIndex].answers.forEach((answerText, index) => {
        const button = document.createElement("button");
        button.type = "button";
        button.textContent = answerText;

        button.addEventListener("click", () => selectAnswer(index, button));

        answerArea.appendChild(button);
    });
}

function selectAnswer(selectedIndex, selectedButton) {
    if (answered) return;

    answered = true;

    const current = questions[questionIndex];
    const buttons = $("quizAnswers").querySelectorAll("button");
    const correct = selectedIndex === current.correct;

    if (correct) {
        quizScore++;
        selectedButton.classList.add("correct");
    } else {
        selectedButton.classList.add("wrong");
        buttons[current.correct].classList.add("correct");
    }

    buttons.forEach((button) => {
        button.disabled = true;
    });

    // Show feedback after every answer. The score remains hidden.
    $("quizFeedback").textContent =
        (correct ? "✓ Correct! " : "✗ Not quite. ") + current.explanation;

    $("quizFeedback").style.color =
        correct ? "#00ff88" : "#ff879a";

    $("nextQuestion").hidden = false;
    $("nextQuestion").textContent =
        questionIndex === questions.length - 1
            ? "VIEW FINAL SCORE"
            : "NEXT QUESTION →";
}

$("nextQuestion").addEventListener("click", () => {
    if (!answered) return;

    if (questionIndex < questions.length - 1) {
        questionIndex++;
        loadQuestion();
    } else {
        finishQuiz();
    }
});

function finishQuiz() {
    quizFinished = true;
    quizPassed = quizScore >= 7;

    $("quizCounter").textContent = "QUIZ COMPLETED";
    $("quizPoints").textContent = `SCORE: ${quizScore}/${questions.length}`;
    $("quizProgress").style.width = "100%";
    $("questionText").textContent = "Your final result";

    $("quizAnswers").innerHTML = "";
    $("quizFeedback").textContent = "";
    $("nextQuestion").hidden = true;

    const final = $("quizFinal");
    final.hidden = false;

    const heading = document.createElement("strong");
    heading.textContent = `${quizScore} / ${questions.length}`;

    const message = document.createElement("p");
    message.textContent = quizPassed
        ? "Well done! You passed the mini-quiz."
        : "You need at least 7 correct answers. Review the lesson and try again.";

    final.replaceChildren(heading, message);

    $("restartQuiz").hidden = false;
    updateProgress();
}

$("restartQuiz").addEventListener("click", () => {
    quizScore = 0;
    questionIndex = 0;
    quizFinished = false;
    quizPassed = false;

    loadQuestion();
    updateProgress();

    $("quizFinal").hidden = true;
    $("restartQuiz").hidden = true;
});

// PROGRESS TRACKING
// The checker, quiz, and successful quiz result determine lesson progress.

function updateProgress() {
    let progress = 0;

    if (passwordChecked) progress += 25;
    if (quizFinished) progress += 50;
    if (quizPassed) progress += 25;

    if (lessonCompleted) progress = 100;

    progressText.textContent = progress + "%";
    progressBar.style.width = progress + "%";

    if (lessonCompleted) {
        progressMessage.textContent = "Lesson completed successfully!";
    } else if (quizPassed && passwordChecked) {
        progressMessage.textContent = "All lesson activities completed. You can finish the lesson.";
    } else if (quizFinished && !quizPassed) {
        progressMessage.textContent = "Retry the mini-quiz and score at least 7/10.";
    } else {
        progressMessage.textContent =
            "Check a sample password and complete the 10-question mini-quiz.";
    }
}

// COMPLETE LESSON
completeBtn.addEventListener("click", () => {
    if (lessonCompleted) return;

    if (!passwordChecked) {
        completionStatus.textContent =
            "First, test a fictional sample in the Password Checker.";
        $("passwordInput").scrollIntoView({
            behavior: "smooth",
            block: "center"
        });
        return;
    }

    if (!quizFinished) {
        completionStatus.textContent =
            "Complete all 10 mini-quiz questions first.";
        document.querySelector(".challenge").scrollIntoView({
            behavior: "smooth",
            block: "center"
        });
        return;
    }

    if (!quizPassed) {
        completionStatus.textContent =
            `Your score is ${quizScore}/10. Score at least 7/10 to complete the lesson.`;
        $("quizFinal").scrollIntoView({
            behavior: "smooth",
            block: "center"
        });
        return;
    }

    lessonCompleted = true;

    progressText.textContent = "100%";
    progressBar.style.width = "100%";
    progressMessage.textContent = "Lesson completed successfully!";

    completionStatus.textContent =
        `Congratulations! Lesson 2 completed. Your quiz score: ${quizScore}/10.`;

    completeBtn.textContent = "LESSON COMPLETED";
    completeBtn.disabled = true;

    nextLessonLink.hidden = false;

    completionStatus.scrollIntoView({
        behavior: "smooth",
        block: "center"
    });
});

// Start the quiz when the page loads.
loadQuestion();
updateProgress();
