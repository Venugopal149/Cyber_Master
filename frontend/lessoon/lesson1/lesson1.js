// ==========================================
// CYBER MASTER - LESSON 1
// ==========================================


// ==========================================
// SECTION NAVIGATION
// ==========================================

const lessonSections = [
    "intro",
    "cybersecurity",
    "importance",
    "threats",
    "cia",
    "simulation",
    "quiz",
    "summary"
];


function goToSection(sectionId) {

    // Hide all sections
    document.querySelectorAll(".lesson-section").forEach(function(section) {
        section.classList.remove("active");
    });

    // Remove active state from sidebar buttons
    document.querySelectorAll(".nav-btn").forEach(function(button) {
        button.classList.remove("active");
    });

    // Show selected section
    const section = document.getElementById(sectionId);

    if (section) {
        section.classList.add("active");
    }

    // Activate matching sidebar button
    const navButton = document.querySelector(
        `.nav-btn[data-section="${sectionId}"]`
    );

    if (navButton) {
        navButton.classList.add("active");
    }

    // Update progress
    updateProgress(sectionId);

    // Start quiz when Quiz section opens
    if (sectionId === "quiz") {
        startQuiz();
    }

    // Scroll content to top
    window.scrollTo({
        top: 0,
        behavior: "smooth"
    });
}


// ==========================================
// PROGRESS
// ==========================================

function updateProgress(sectionId) {

    const index = lessonSections.indexOf(sectionId);

    if (index === -1) {
        return;
    }

    const progress = Math.round(
        (index / (lessonSections.length - 1)) * 100
    );

    const progressBar = document.getElementById("progressBar");
    const progressText = document.getElementById("progressText");

    if (progressBar) {
        progressBar.style.width = progress + "%";
    }

    if (progressText) {
        progressText.textContent = progress + "% Complete";
    }
}


// ==========================================
// SIDEBAR BUTTONS
// ==========================================

document.addEventListener("DOMContentLoaded", function() {

    document.querySelectorAll(".nav-btn").forEach(function(button) {

        button.addEventListener("click", function() {

            const sectionId = this.getAttribute("data-section");

            if (sectionId) {
                goToSection(sectionId);
            }

        });

    });

    // Start with Introduction
    goToSection("intro");

    console.log("LESSON1 JS LOADED");

});


// ==========================================
// CIA TRIAD
// ==========================================

function showCIA(type) {

    const result = document.getElementById("ciaResult");

    if (!result) {
        return;
    }

    const ciaInfo = {

        confidentiality: {
            icon: "🔒",
            title: "Confidentiality",
            text: "Only authorized people should be able to access information."
        },

        integrity: {
            icon: "🛡",
            title: "Integrity",
            text: "Information should remain accurate, complete and protected from unauthorized changes."
        },

        availability: {
            icon: "⚡",
            title: "Availability",
            text: "Authorized users should be able to access information when they need it."
        }

    };

    const info = ciaInfo[type];

    if (!info) {
        return;
    }

    result.innerHTML = `
        <span>${info.icon}</span>
        <div>
            <strong>${info.title}</strong>
            <p>${info.text}</p>
        </div>
    `;
}


// ==========================================
// SECURITY SIMULATION
// ==========================================

function runSimulation() {

    const output = document.getElementById("simulationOutput");
    const status = document.getElementById("simulationStatus");

    if (!output || !status) {
        return;
    }

    status.textContent = "SCANNING...";

    output.innerHTML = `
        <p>[SYSTEM] Security monitoring started...</p>
        <p>[SCAN] Monitoring network activity...</p>
        <p>[SCAN] Checking incoming events...</p>
    `;

    setTimeout(function() {

        output.innerHTML += `
            <p>[WARNING] Suspicious activity detected!</p>
            <p>[ALERT] Possible unauthorized access attempt.</p>
        `;

    }, 1000);

    setTimeout(function() {

        output.innerHTML += `
            <p>[DEFENSE] Security control activated.</p>
            <p>[SYSTEM] Threat blocked successfully.</p>
        `;

        status.textContent = "THREAT BLOCKED";

    }, 2000);

}


function resetSimulation() {

    const output = document.getElementById("simulationOutput");
    const status = document.getElementById("simulationStatus");

    if (!output || !status) {
        return;
    }

    status.textContent = "SYSTEM READY";

    output.innerHTML = `
        <p>[SYSTEM] Cybersecurity monitoring system ready.</p>
        <p>[INFO] Waiting for security events...</p>
    `;
}


// ==========================================
// MINI QUIZ
// ==========================================

const quizQuestions = [

    {
        question: "What is the main goal of cybersecurity?",
        answers: [
            "Protect digital systems, networks and data",
            "Make computers run faster",
            "Create social media accounts",
            "Increase internet speed"
        ],
        correct: 0
    },

    {
        question: "Which of the following is a common cyber threat?",
        answers: [
            "Phishing",
            "Printing",
            "Typing",
            "Charging a laptop"
        ],
        correct: 0
    },

    {
        question: "What does confidentiality mean in the CIA Triad?",
        answers: [
            "Information is available to everyone",
            "Only authorized people can access information",
            "Information is always deleted",
            "Networks are made faster"
        ],
        correct: 1
    },

    {
        question: "What is phishing?",
        answers: [
            "A method of cooling a computer",
            "A type of fake message or website used to trick users",
            "A way to increase storage",
            "A network cable"
        ],
        correct: 1
    },

    {
        question: "What does availability mean?",
        answers: [
            "Information is hidden forever",
            "Information is changed regularly",
            "Authorized users can access information when needed",
            "Passwords are shared with everyone"
        ],
        correct: 2
    }

];


let currentQuestion = 0;
let quizAnswered = false;
let quizStarted = false;


// ==========================================
// START QUIZ
// ==========================================

function startQuiz() {

    // Don't reset the quiz every time the user
    // clicks the sidebar while already taking it.
    if (quizStarted) {
        return;
    }

    quizStarted = true;
    currentQuestion = 0;
    quizAnswered = false;

    showQuestion();
}


// ==========================================
// SHOW QUESTION
// ==========================================

function showQuestion() {

    const questionNumber = document.getElementById("questionNumber");
    const questionText = document.getElementById("questionText");
    const answersContainer = document.getElementById("answers");
    const feedback = document.getElementById("quizFeedback");
    const nextButton = document.getElementById("quizNext");

    if (!questionNumber ||
        !questionText ||
        !answersContainer ||
        !nextButton) {

        console.error("Quiz elements not found.");
        return;
    }

    const question = quizQuestions[currentQuestion];

    quizAnswered = false;

    // Question number
    questionNumber.textContent = currentQuestion + 1;

    // Question text
    questionText.textContent = question.question;

    // Clear old answers
    answersContainer.innerHTML = "";

    // Clear feedback
    if (feedback) {
        feedback.textContent = "";
        feedback.className = "quiz-feedback";
    }

    // Disable next button
    nextButton.disabled = true;
    nextButton.classList.remove("quiz-ready");

    // Create answers
    question.answers.forEach(function(answer, index) {

        const answerButton = document.createElement("button");

        answerButton.type = "button";
        answerButton.className = "answer-btn";
        answerButton.textContent = answer;

        answerButton.addEventListener("click", function() {
            selectAnswer(index);
        });

        answersContainer.appendChild(answerButton);

    });
}


// ==========================================
// SELECT ANSWER
// ==========================================

function selectAnswer(selectedIndex) {

    // Prevent selecting another answer
    // after one has already been selected.
    if (quizAnswered) {
        return;
    }

    quizAnswered = true;

    const question = quizQuestions[currentQuestion];

    const answerButtons = document.querySelectorAll(".answer-btn");
    const feedback = document.getElementById("quizFeedback");
    const nextButton = document.getElementById("quizNext");

    answerButtons.forEach(function(button, index) {

        button.disabled = true;

        if (index === question.correct) {
            button.classList.add("correct");
        }

        if (index === selectedIndex && selectedIndex !== question.correct) {
            button.classList.add("wrong");
        }

    });

    // Feedback
    if (feedback) {

        if (selectedIndex === question.correct) {

            feedback.textContent = "✓ Correct! Well done.";
            feedback.classList.add("correct");

        } else {

            feedback.textContent =
                "✗ Incorrect. The correct answer is highlighted.";
            feedback.classList.add("wrong");

        }

    }

    // Enable next button
    if (nextButton) {

        nextButton.disabled = false;

        // Add blinking/highlight effect
        nextButton.classList.add("quiz-ready");

    }
}


// ==========================================
// NEXT QUESTION
// ==========================================

function nextQuestion() {

    if (!quizAnswered) {
        return;
    }

    currentQuestion++;

    // More questions remain
    if (currentQuestion < quizQuestions.length) {

        showQuestion();

        return;
    }

    // Quiz finished
    quizStarted = false;

    goToSection("summary");
}


// ==========================================
// COMPLETE LESSON
// ==========================================

function completeLesson() {

    const message = document.getElementById("completionMessage");

    if (message) {
        message.textContent =
            "✓ Lesson completed successfully!";
    }

    // Update progress to 100%
    const progressBar = document.getElementById("progressBar");
    const progressText = document.getElementById("progressText");

    if (progressBar) {
        progressBar.style.width = "100%";
    }

    if (progressText) {
        progressText.textContent = "100% Complete";
    }

    console.log("LESSON 1 COMPLETED");
}


// ==========================================
// QUIZ BUTTON ANIMATION
// ==========================================

const quizStyle = document.createElement("style");

quizStyle.textContent = `

    .quiz-next.quiz-ready {
        animation: quizNextPulse 1s infinite;
        cursor: pointer;
    }

    @keyframes quizNextPulse {
        0%, 100% {
            transform: scale(1);
            opacity: 1;
        }

        50% {
            transform: scale(1.06);
            opacity: 0.75;
        }
    }

    .answer-btn {
        cursor: pointer;
    }

    .answer-btn:disabled {
        cursor: default;
    }

    .answer-btn.correct {
        outline: 2px solid #00ff88;
    }

    .answer-btn.wrong {
        outline: 2px solid #ff4d6d;
    }

`;

document.head.appendChild(quizStyle);


// ==========================================
// MAKE FUNCTIONS AVAILABLE TO HTML
// ==========================================

window.goToSection = goToSection;
window.showCIA = showCIA;
window.runSimulation = runSimulation;
window.resetSimulation = resetSimulation;
window.nextQuestion = nextQuestion;
window.completeLesson = completeLesson;