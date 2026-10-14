
/* ==========================================
   CYBER MASTER - LESSON 1
   10-question quiz + minimum passing score 7/10
========================================== */

const sections = [
    "intro", "cybersecurity", "importance", "threats",
    "cia", "simulation", "quiz", "summary"
];

const PASS_MARK = 7;

let currentSection = "intro";
let completedSections = new Set();
let currentQuestion = 0;
let quizScore = 0;
let answeredCurrentQuestion = false;
let quizCompleted = false;
let lessonCompleted = false;
let simulationCompleted = false;
let ciaSelected = false;
let quizPopup = null;

const questions = [
    {
        question: "What is the main goal of cybersecurity?",
        options: ["Protect systems, networks and data", "Make computers slower", "Create social media accounts", "Increase advertisements"],
        answer: 0,
        explanation: "Cybersecurity protects digital systems, networks and information."
    },
    {
        question: "Which of these is a common cyber threat?",
        options: ["Software updates", "Phishing", "Data backups", "Firewalls"],
        answer: 1,
        explanation: "Phishing uses fake messages or websites to deceive people."
    },
    {
        question: "What does confidentiality mean?",
        options: ["Everyone can access information", "Only authorized people can access information", "Information must be deleted", "Computers must remain switched off"],
        answer: 1,
        explanation: "Confidentiality protects information from unauthorized access."
    },
    {
        question: "What is a phishing attack?",
        options: ["Creating a backup", "Upgrading computer hardware", "Improving internet speed", "Using fake messages to deceive users"],
        answer: 3,
        explanation: "Phishing tricks people into sharing information or clicking unsafe links."
    },
    {
        question: "What does availability mean in the CIA Triad?",
        options: ["Information is hidden from everyone", "Information can never change", "Authorized users can access information when needed", "Everyone uses the same password"],
        answer: 2,
        explanation: "Availability means authorized users can access systems when required."
    },
    {
        question: "Which of these is malware?",
        options: ["Firewall", "Ransomware", "Password manager", "Security update"],
        answer: 1,
        explanation: "Ransomware is malicious software that can lock or encrypt files."
    },
    {
        question: "Which password practice is safer?",
        options: ["Use your name", "Use 123456", "Reuse the same password everywhere", "Use a long, unique password for each account"],
        answer: 3,
        explanation: "Long, unique passwords help protect accounts."
    },
    {
        question: "What is the purpose of a firewall?",
        options: ["Control network traffic using security rules", "Create computer screens", "Write documents automatically", "Increase file sizes"],
        answer: 0,
        explanation: "A firewall filters network traffic according to security rules."
    },
    {
        question: "What does multifactor authentication (MFA) use?",
        options: ["Only a username", "One password for every website", "Two or more different types of verification", "No verification"],
        answer: 2,
        explanation: "MFA adds extra verification, such as an authenticator app or security key."
    },
    {
        question: "You receive a suspicious email asking for your password. What should you do?",
        options: ["Click the link immediately", "Reply with your password", "Forward it to everyone", "Verify the sender and avoid suspicious links"],
        answer: 3,
        explanation: "Verify unexpected requests through a trusted channel before taking action."
    }
];

document.addEventListener("DOMContentLoaded", function () {
    setupSidebar();
    setupNextButtons();
    updateSidebarLocks();
    updateProgress();
    goToSection("intro", true);
    loadQuestion();
});

/* SIDEBAR */

function setupSidebar() {
    document.querySelectorAll(".nav-btn").forEach(button => {
        button.addEventListener("click", function () {
            goToSection(button.dataset.section);
        });
    });
}

function setupNextButtons() {
    document.querySelectorAll(".primary-btn, .next-btn").forEach(button => {
        const action = button.getAttribute("onclick");
        if (!action) return;

        const match = action.match(/goToSection\(['"]([^'"]+)['"]\)/);
        if (!match) return;

        const target = match[1];
        button.removeAttribute("onclick");

        button.addEventListener("click", () => advanceTo(target));
    });
}

function advanceTo(target) {
    const currentIndex = sections.indexOf(currentSection);
    const targetIndex = sections.indexOf(target);

    if (targetIndex !== currentIndex + 1) {
        showNotice("Please complete the topics in order.");
        return;
    }

    if (currentSection === "simulation" && !simulationCompleted) {
        showNotice("Run the security simulation before continuing.");
        return;
    }

    if (currentSection === "cia" && !ciaSelected) {
        showNotice("Select a CIA Triad principle before continuing.");
        return;
    }

    if (currentSection === "quiz") {
        showNotice("Complete the quiz and score at least 7/10.");
        return;
    }

    completedSections.add(currentSection);
    updateProgress();
    updateSidebarLocks();
    goToSection(target);
}

function isUnlocked(id) {
    const index = sections.indexOf(id);
    if (index === -1) return false;
    if (index === 0) return true;

    if (id === "quiz" && !simulationCompleted) return false;
    if (id === "summary" && (!quizCompleted || quizScore < PASS_MARK)) return false;

    return completedSections.has(sections[index - 1]);
}

function updateSidebarLocks() {
    document.querySelectorAll(".nav-btn").forEach(button => {
        const id = button.dataset.section;
        const unlocked = isUnlocked(id);

        button.disabled = !unlocked;
        button.classList.toggle("locked", !unlocked);
        button.classList.toggle("completed", completedSections.has(id));
        button.title = unlocked ? "Open " + id : "Complete the previous topic to unlock";
        button.setAttribute("aria-disabled", String(!unlocked));

        const number = button.querySelector("span");
        if (number) number.textContent = sections.indexOf(id) + 1;
    });
}

function goToSection(id, force = false) {
    if (!sections.includes(id)) return;

    if (!force && !isUnlocked(id)) {
        showNotice("This topic is locked. Complete the previous topic first.");
        return;
    }

    if (id === "summary" && (!quizCompleted || quizScore < PASS_MARK)) {
        showNotice("You must pass the quiz with at least 7/10.");
        return;
    }

    currentSection = id;

    document.querySelectorAll(".lesson-section").forEach(section => {
        section.classList.toggle("active", section.id === id);
    });

    document.querySelectorAll(".nav-btn").forEach(button => {
        button.classList.toggle("active", button.dataset.section === id);
    });

    updateSidebarLocks();
    window.scrollTo({ top: 0, behavior: "smooth" });
}

function updateProgress() {
    const text = document.getElementById("progressText");
    const bar = document.getElementById("progressBar");
    const percentage = Math.round(completedSections.size / sections.length * 100);

    if (text) text.textContent = percentage + "% Complete";
    if (bar) bar.style.width = percentage + "%";
}

/* CIA TRIAD */

function showCIA(type) {
    const result = document.getElementById("ciaResult");

    const details = {
        confidentiality: {
            icon: "🔒",
            title: "Confidentiality",
            text: "Only authorized people should access private information. Example: protecting files with access permissions."
        },
        integrity: {
            icon: "🛡",
            title: "Integrity",
            text: "Information should remain accurate and protected from unauthorized changes. Example: checking a file's hash."
        },
        availability: {
            icon: "⚡",
            title: "Availability",
            text: "Authorized users should be able to access systems when needed. Example: maintaining backups and reliable services."
        }
    };

    if (!result || !details[type]) return;

    const item = details[type];
    result.replaceChildren();

    const icon = document.createElement("span");
    icon.textContent = item.icon;

    const content = document.createElement("div");
    const heading = document.createElement("h3");
    heading.textContent = item.title;

    const paragraph = document.createElement("p");
    paragraph.textContent = item.text;

    content.append(heading, paragraph);
    result.append(icon, content);
    ciaSelected = true;
}

/* SECURITY SIMULATION */

function runSimulation() {
    const output = document.getElementById("simulationOutput");
    const status = document.getElementById("simulationStatus");
    if (!output || !status) return;

    output.replaceChildren();

    [
        "[SYSTEM] Security monitoring started.",
        "[INFO] Checking incoming network activity...",
        "[ALERT] Unusual login activity detected.",
        "[ANALYSIS] The event requires further investigation.",
        "[ACTION] Additional verification is recommended.",
        "[RESULT] Security monitoring completed successfully."
    ].forEach(message => {
        const line = document.createElement("p");
        line.textContent = message;
        output.appendChild(line);
    });

    status.textContent = "SCAN COMPLETE";
    simulationCompleted = true;
    completedSections.add("simulation");

    updateProgress();
    updateSidebarLocks();
    showNotice("Simulation completed! You can now continue to the quiz.");
}

function resetSimulation() {
    const output = document.getElementById("simulationOutput");
    const status = document.getElementById("simulationStatus");

    if (output) {
        output.innerHTML =
            "<p>[SYSTEM] Cybersecurity monitoring system ready.</p>" +
            "<p>[INFO] Waiting for security events...</p>";
    }

    if (status) status.textContent = "SYSTEM READY";

    simulationCompleted = false;
    completedSections.delete("simulation");
    completedSections.delete("quiz");
    completedSections.delete("summary");

    quizCompleted = false;
    lessonCompleted = false;
    currentQuestion = 0;
    quizScore = 0;
    answeredCurrentQuestion = false;

    closeQuizPopup();
    updateProgress();
    updateSidebarLocks();
    showNotice("Simulation reset. Run it again to continue.");
}

/* QUIZ */

function loadQuestion() {
    const number = document.getElementById("questionNumber");
    const questionText = document.getElementById("questionText");
    const answers = document.getElementById("answers");
    const feedback = document.getElementById("quizFeedback");
    const nextButton = document.getElementById("quizNext");

    if (!number || !questionText || !answers || !feedback || !nextButton) return;

    if (currentQuestion >= questions.length) {
        if (quizCompleted) showQuizResult();
        return;
    }

    const item = questions[currentQuestion];

    number.textContent = currentQuestion + 1;
    questionText.textContent = item.question;
    answers.replaceChildren();
    feedback.textContent = "";
    feedback.style.color = "";
    feedback.style.fontWeight = "";

    nextButton.disabled = true;
    nextButton.textContent = currentQuestion === questions.length - 1
        ? "FINISH QUIZ →"
        : "NEXT QUESTION →";

    answeredCurrentQuestion = false;

    item.options.forEach((option, index) => {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "answer-btn";
        button.textContent = option;
        button.addEventListener("click", () => selectAnswer(index));
        answers.appendChild(button);
    });
}

/* ANSWER POPUP */

function createQuizPopup() {
    if (quizPopup) return quizPopup;

    const overlay = document.createElement("div");
    overlay.id = "quizResultPopup";

    Object.assign(overlay.style, {
        position: "fixed", inset: "0", zIndex: "10000",
        display: "none", alignItems: "center", justifyContent: "center",
        padding: "20px", background: "rgba(2,7,20,.88)",
        backdropFilter: "blur(7px)"
    });

    const card = document.createElement("div");
    Object.assign(card.style, {
        width: "100%", maxWidth: "480px", maxHeight: "85vh",
        overflowY: "auto", boxSizing: "border-box", padding: "28px",
        border: "1px solid #00eaff", borderRadius: "18px",
        background: "linear-gradient(145deg,#101827,#080d18)",
        color: "#fff", boxShadow: "0 0 35px rgba(0,234,255,.2)",
        fontFamily: "Arial,sans-serif", textAlign: "center"
    });

    const icon = document.createElement("div");
    icon.id = "quizPopupIcon";
    Object.assign(icon.style, { fontSize: "42px", marginBottom: "10px" });

    const heading = document.createElement("h2");
    heading.id = "quizPopupHeading";
    Object.assign(heading.style, { margin: "0 0 18px", fontSize: "25px", color: "#00eaff" });

    function makeLabel(text) {
        const p = document.createElement("p");
        p.textContent = text;
        Object.assign(p.style, {
            margin: "16px 0 6px", color: "#aab8ca",
            fontSize: "12px", letterSpacing: "1px"
        });
        return p;
    }

    const selectedLabel = makeLabel("YOUR SELECTED ANSWER");
    const selected = document.createElement("div");
    selected.id = "quizPopupSelected";

    Object.assign(selected.style, {
        padding: "12px", border: "1px solid #ff4d6d",
        borderRadius: "9px", background: "rgba(255,77,109,.08)",
        color: "#fff", lineHeight: "1.5", overflowWrap: "anywhere"
    });

    const correctLabel = makeLabel("CORRECT ANSWER");
    const correct = document.createElement("div");
    correct.id = "quizPopupCorrect";

    Object.assign(correct.style, {
        padding: "12px", border: "1px solid #00ff88",
        borderRadius: "9px", background: "rgba(0,255,136,.08)",
        color: "#00ff88", lineHeight: "1.5", overflowWrap: "anywhere"
    });

    const explanationLabel = makeLabel("EXPLANATION");
    const explanation = document.createElement("p");
    explanation.id = "quizPopupExplanation";
    Object.assign(explanation.style, {
        margin: "0 0 22px", color: "#e0e8f5",
        fontSize: "14px", lineHeight: "1.7", textAlign: "left"
    });

    const action = document.createElement("button");
    action.id = "quizPopupAction";
    action.type = "button";

    Object.assign(action.style, {
        width: "100%", padding: "14px 18px", border: "none",
        borderRadius: "9px", background: "linear-gradient(90deg,#00bfff,#00eaff)",
        color: "#06111d", fontWeight: "bold", fontSize: "14px", cursor: "pointer"
    });

    card.append(
        icon, heading, selectedLabel, selected,
        correctLabel, correct, explanationLabel, explanation, action
    );

    overlay.appendChild(card);
    document.body.appendChild(overlay);
    quizPopup = overlay;
    return overlay;
}

function showAnswerPopup(item, selectedIndex, isCorrect) {
    const popup = createQuizPopup();

    popup.querySelector("#quizPopupIcon").textContent = isCorrect ? "✓" : "✕";
    popup.querySelector("#quizPopupIcon").style.color = isCorrect ? "#00ff88" : "#ff4d6d";

    const heading = popup.querySelector("#quizPopupHeading");
    heading.textContent = isCorrect ? "CORRECT ANSWER!" : "NOT QUITE!";
    heading.style.color = isCorrect ? "#00ff88" : "#ff4d6d";

    const selected = popup.querySelector("#quizPopupSelected");
    selected.textContent = item.options[selectedIndex];
    selected.style.borderColor = isCorrect ? "#00ff88" : "#ff4d6d";

    popup.querySelector("#quizPopupCorrect").textContent = item.options[item.answer];
    popup.querySelector("#quizPopupExplanation").textContent = item.explanation;

    const action = popup.querySelector("#quizPopupAction");
    action.textContent = currentQuestion === questions.length - 1
        ? "VIEW FINAL SCORE →"
        : "CONTINUE TO NEXT QUESTION →";

    action.onclick = function () {
        closeQuizPopup();

        if (currentQuestion === questions.length - 1) {
            nextQuestion();
        } else {
            currentQuestion++;
            loadQuestion();
        }
    };

    popup.style.display = "flex";
    action.focus();
}

function closeQuizPopup() {
    if (quizPopup) quizPopup.style.display = "none";
}

function selectAnswer(selectedIndex) {
    if (answeredCurrentQuestion || quizCompleted) return;

    const item = questions[currentQuestion];
    if (!item) return;

    const buttons = document.querySelectorAll("#answers .answer-btn");
    answeredCurrentQuestion = true;

    const isCorrect = selectedIndex === item.answer;

    buttons.forEach((button, index) => {
        button.disabled = true;
        if (index === item.answer) button.classList.add("correct");
        if (index === selectedIndex && !isCorrect) button.classList.add("incorrect");
    });

    if (isCorrect) quizScore++;

    const nextButton = document.getElementById("quizNext");
    if (nextButton) nextButton.disabled = true;

    showAnswerPopup(item, selectedIndex, isCorrect);
}

function nextQuestion() {
    if (quizCompleted) return;

    if (!answeredCurrentQuestion) {
        showNotice("Choose an answer before continuing.");
        return;
    }

    if (currentQuestion < questions.length - 1) {
        currentQuestion++;
        loadQuestion();
        return;
    }

    quizCompleted = true;

    if (quizScore >= PASS_MARK) {
        completedSections.add("quiz");
    } else {
        completedSections.delete("quiz");
        completedSections.delete("summary");
    }

    updateProgress();
    updateSidebarLocks();
    showQuizResult();
    showFinalScorePopup();
}

function showFinalScorePopup() {
    const popup = createQuizPopup();
    const passed = quizScore >= PASS_MARK;
    const percentage = Math.round(quizScore / questions.length * 100);

    popup.querySelector("#quizPopupIcon").textContent = passed ? "🏆" : "📘";

    const heading = popup.querySelector("#quizPopupHeading");
    heading.textContent = passed ? "QUIZ PASSED!" : "TRY AGAIN!";
    heading.style.color = passed ? "#00ff88" : "#ff4d6d";

    const selected = popup.querySelector("#quizPopupSelected");
    selected.textContent = quizScore + " out of 10 correct (" + percentage + "%)";
    selected.style.borderColor = passed ? "#00ff88" : "#ff4d6d";
    selected.style.color = passed ? "#00ff88" : "#ff4d6d";

    popup.querySelector("#quizPopupCorrect").textContent =
        passed ? "Required score: 7/10 — PASSED" : "Required score: 7/10 — NOT PASSED";

    popup.querySelector("#quizPopupExplanation").textContent = passed
        ? "Great work! You passed Lesson 1. Continue to the summary and complete the lesson."
        : "You need at least 7 out of 10 to pass. Review the lesson topics and retry the quiz.";

    const action = popup.querySelector("#quizPopupAction");
    action.textContent = passed ? "CONTINUE TO SUMMARY →" : "RETRY QUIZ →";

    action.onclick = function () {
        closeQuizPopup();
        if (passed) {
            goToSection("summary");
        } else {
            retryQuiz();
        }
    };

    popup.style.display = "flex";
    action.focus();
}

function showQuizResult() {
    const questionText = document.getElementById("questionText");
    const answers = document.getElementById("answers");
    const feedback = document.getElementById("quizFeedback");
    const nextButton = document.getElementById("quizNext");
    const number = document.getElementById("questionNumber");

    if (!questionText || !answers || !feedback || !nextButton || !quizCompleted) return;

    if (number) number.textContent = questions.length;
    questionText.textContent = "Quiz Completed!";
    answers.replaceChildren();

    feedback.style.color = quizScore >= PASS_MARK ? "#00ff88" : "#ff4d6d";
    feedback.style.fontWeight = "bold";
    feedback.textContent = "Your score: " + quizScore + " out of 10. " +
        (quizScore >= PASS_MARK
            ? "You passed! Continue to the summary."
            : "You need 7/10. Please retry the quiz.");

    nextButton.disabled = true;
    nextButton.textContent = quizScore >= PASS_MARK ? "QUIZ PASSED" : "RETRY REQUIRED";
}

function retryQuiz() {
    quizScore = 0;
    currentQuestion = 0;
    answeredCurrentQuestion = false;
    quizCompleted = false;
    lessonCompleted = false;

    completedSections.delete("quiz");
    completedSections.delete("summary");

    const message = document.getElementById("completionMessage");
    if (message) message.textContent = "";

    const completeButton = document.querySelector(".complete-btn");
    if (completeButton) {
        completeButton.disabled = false;
        completeButton.textContent = "COMPLETE LESSON";
    }

    const oldContinue = document.getElementById("continueLesson2");
    if (oldContinue) oldContinue.remove();

    updateProgress();
    updateSidebarLocks();
    loadQuestion();
    goToSection("quiz");
}

/* COMPLETE LESSON */

function completeLesson() {
    if (!quizCompleted || quizScore < PASS_MARK) {
        showNotice("Score at least 7/10 to complete Lesson 1.");
        return;
    }

    if (lessonCompleted) return;

    lessonCompleted = true;
    completedSections.add("summary");

    const message = document.getElementById("completionMessage");
    const button = document.querySelector(".complete-btn");

    updateProgress();
    updateSidebarLocks();

    if (message) {
        message.textContent = "Lesson 1 completed successfully! Quiz score: " + quizScore + "/10.";
    }

    if (button) {
        button.textContent = "✓ LESSON COMPLETED";
        button.disabled = true;
    }

    let continueButton = document.getElementById("continueLesson2");

    if (!continueButton) {
        continueButton = document.createElement("button");
        continueButton.id = "continueLesson2";
        continueButton.type = "button";
        continueButton.textContent = "CONTINUE TO LESSON 2 →";

        Object.assign(continueButton.style, {
            display: "block",
            margin: "20px auto",
            padding: "14px 24px",
            border: "none",
            borderRadius: "8px",
            background: "linear-gradient(90deg,#00bfff,#00ff88)",
            color: "#06111d",
            fontWeight: "bold",
            cursor: "pointer"
        });

        continueButton.onclick = function () {
            if (quizCompleted && quizScore >= PASS_MARK && lessonCompleted) {
                window.location.href = "../lesson2/lesson2.html";
            } else {
                showNotice("Pass Lesson 1 before continuing.");
            }
        };

        if (message) message.insertAdjacentElement("afterend", continueButton);
        else if (button) button.insertAdjacentElement("afterend", continueButton);
    }

    continueButton.style.display = "block";
}

/* NOTIFICATION */

function showNotice(message) {
    let notice = document.getElementById("lessonNotice");

    if (!notice) {
        notice = document.createElement("div");
        notice.id = "lessonNotice";

        Object.assign(notice.style, {
            position: "fixed", bottom: "24px", left: "50%",
            transform: "translateX(-50%)", zIndex: "9999",
            maxWidth: "90%", padding: "14px 20px",
            border: "1px solid #00eaff", borderRadius: "10px",
            background: "#101827", color: "#fff", fontSize: "14px",
            boxShadow: "0 0 18px rgba(0,234,255,.25)"
        });

        document.body.appendChild(notice);
    }

    notice.textContent = message;
    notice.style.display = "block";

    if (notice.hideTimer) clearTimeout(notice.hideTimer);

    notice.hideTimer = setTimeout(() => {
        notice.style.display = "none";
    }, 3000);
}

/* GLOBAL FUNCTIONS */

window.goToSection = goToSection;
window.showCIA = showCIA;
window.runSimulation = runSimulation;
window.resetSimulation = resetSimulation;
window.nextQuestion = nextQuestion;
window.completeLesson = completeLesson;
window.retryQuiz = retryQuiz;
