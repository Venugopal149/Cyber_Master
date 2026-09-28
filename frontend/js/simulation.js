<<<<<<< Updated upstream
document.addEventListener("DOMContentLoaded", function () {

    const buttons = document.querySelectorAll(".start-btn");
    const messageBox = document.getElementById("messageBox");

    buttons.forEach(function (button) {

        button.addEventListener("click", function () {

            const simulationNumber = this.dataset.simulation;

            if (simulationNumber === "1") {

                window.location.href = "simulation-01.html";

            } else {

                showMessage(
                    "Simulation " +
                    simulationNumber +
                    " is currently being developed."
                );

            }

        });

    });


    function showMessage(message) {

        messageBox.textContent = message;

        messageBox.classList.add("show");

        setTimeout(function () {
            messageBox.classList.remove("show");
        }, 2500);

    }

});
=======
// ==========================================
// CYBER MASTER - SIMULATION 01
// Suspicious Network Activity
// ==========================================

let currentTask = 1;
let score = 0;
let xp = 0;
let hintsUsed = 0;

const totalTasks = 5;

// ------------------------------------------
// START SIMULATION
// ------------------------------------------

function startSimulation() {
    const startScreen = document.getElementById("startScreen");
    const incidentScreen = document.getElementById("incidentScreen");

    if (startScreen) {
        startScreen.style.display = "none";
    }

    if (incidentScreen) {
        incidentScreen.style.display = "block";
    }

    showTask(1);
}


// ------------------------------------------
// SHOW TASK
// ------------------------------------------

function showTask(taskNumber) {

    currentTask = taskNumber;

    const taskTitle = document.getElementById("taskTitle");
    const taskDescription = document.getElementById("taskDescription");
    const taskArea = document.getElementById("taskArea");

    if (!taskTitle || !taskDescription || !taskArea) {
        console.log("Simulation task elements not found.");
        return;
    }

    updateTaskList();
    updateProgress();

    // -----------------------------
    // TASK 1
    // -----------------------------

    if (taskNumber === 1) {

        taskTitle.textContent = "TASK 1 — IDENTIFY THE INCIDENT";

        taskDescription.textContent =
            "Analyze the network event and identify what type of security incident has been detected.";

        taskArea.innerHTML = `
            <div class="evidence-box">
                <h3>NETWORK EVENT</h3>

                <p><strong>Source:</strong> Unknown Source</p>
                <p><strong>Request:</strong> Unauthorized Access Attempt</p>
                <p><strong>Requests:</strong> 247</p>
                <p><strong>Authentication:</strong> FAILED</p>
                <p><strong>Status:</strong> Suspicious Activity Detected</p>
            </div>

            <h3 class="question-title">
                What type of activity is this?
            </h3>

            <div class="choice-grid">
                <button onclick="answerTask(1, false)">
                    Normal Network Activity
                </button>

                <button onclick="answerTask(1, true)">
                    Suspicious Network Activity
                </button>

                <button onclick="answerTask(1, false)">
                    System Maintenance
                </button>

                <button onclick="answerTask(1, false)">
                    Software Update
                </button>
            </div>

            <div id="taskFeedback"></div>
        `;
    }


    // -----------------------------
    // TASK 2
    // -----------------------------

    else if (taskNumber === 2) {

        taskTitle.textContent = "TASK 2 — INVESTIGATE THE EVIDENCE";

        taskDescription.textContent =
            "Examine the available evidence and determine which indicator is most suspicious.";

        taskArea.innerHTML = `
            <div class="evidence-box">
                <h3>INVESTIGATION DATA</h3>

                <p><strong>Source:</strong> Unknown</p>
                <p><strong>Connection Attempts:</strong> 247</p>
                <p><strong>Successful Logins:</strong> 0</p>
                <p><strong>Failed Authentication:</strong> 247</p>
                <p><strong>Request Type:</strong> Unauthorized Access</p>
            </div>

            <h3 class="question-title">
                Which evidence is the strongest warning sign?
            </h3>

            <div class="choice-grid">

                <button onclick="answerTask(2, false)">
                    Successful login
                </button>

                <button onclick="answerTask(2, true)">
                    Repeated failed authentication attempts
                </button>

                <button onclick="answerTask(2, false)">
                    Normal system activity
                </button>

                <button onclick="answerTask(2, false)">
                    Software update
                </button>

            </div>

            <div id="taskFeedback"></div>
        `;
    }


    // -----------------------------
    // TASK 3
    // -----------------------------

    else if (taskNumber === 3) {

        taskTitle.textContent = "TASK 3 — DETERMINE THREAT LEVEL";

        taskDescription.textContent =
            "Based on the evidence, determine the appropriate threat level.";

        taskArea.innerHTML = `
            <div class="evidence-box">

                <h3>THREAT ANALYSIS</h3>

                <p>Unknown source detected.</p>
                <p>247 unauthorized requests detected.</p>
                <p>Authentication attempts repeatedly failed.</p>
                <p>System has detected abnormal activity.</p>

            </div>

            <h3 class="question-title">
                What is the appropriate threat level?
            </h3>

            <div class="choice-grid">

                <button onclick="answerTask(3, false)">
                    LOW
                </button>

                <button onclick="answerTask(3, false)">
                    MEDIUM
                </button>

                <button onclick="answerTask(3, true)">
                    HIGH
                </button>

                <button onclick="answerTask(3, false)">
                    CRITICAL
                </button>

            </div>

            <div id="taskFeedback"></div>
        `;
    }


    // -----------------------------
    // TASK 4
    // -----------------------------

    else if (taskNumber === 4) {

        taskTitle.textContent = "TASK 4 — RESPOND TO THE INCIDENT";

        taskDescription.textContent =
            "Choose the most appropriate initial response to the suspicious activity.";

        taskArea.innerHTML = `
            <div class="evidence-box">

                <h3>INCIDENT RESPONSE</h3>

                <p>
                    The system detected repeated unauthorized
                    access attempts from an unknown source.
                </p>

                <p>
                    The activity should be handled carefully
                    to prevent further unauthorized access.
                </p>

            </div>

            <h3 class="question-title">
                What should the analyst do?
            </h3>

            <div class="choice-grid">

                <button onclick="answerTask(4, true)">
                    BLOCK SOURCE
                </button>

                <button onclick="answerTask(4, false)">
                    ALLOW ACCESS
                </button>

                <button onclick="answerTask(4, false)">
                    IGNORE
                </button>

                <button onclick="answerTask(4, false)">
                    Disable Security Monitoring
                </button>

            </div>

            <div id="taskFeedback"></div>
        `;
    }


    // -----------------------------
    // TASK 5
    // -----------------------------

    else if (taskNumber === 5) {

        taskTitle.textContent = "TASK 5 — SUBMIT YOUR RESPONSE";

        taskDescription.textContent =
            "Review your investigation and submit the final security response.";

        taskArea.innerHTML = `
            <div class="evidence-box">

                <h3>INCIDENT SUMMARY</h3>

                <p>
                    You identified suspicious network activity.
                </p>

                <p>
                    You analyzed repeated failed authentication
                    attempts and unauthorized requests.
                </p>

                <p>
                    The activity was classified as HIGH risk.
                </p>

            </div>

            <h3 class="question-title">
                Submit your final response.
            </h3>

            <div class="choice-grid">

                <button onclick="answerTask(5, true)">
                    BLOCK AND REPORT INCIDENT
                </button>

                <button onclick="answerTask(5, false)">
                    ALLOW ACTIVITY
                </button>

                <button onclick="answerTask(5, false)">
                    IGNORE INCIDENT
                </button>

            </div>

            <div id="taskFeedback"></div>
        `;
    }
}


// ------------------------------------------
// ANSWER TASK
// ------------------------------------------

function answerTask(taskNumber, correct) {

    const feedback = document.getElementById("taskFeedback");

    if (!feedback) {
        return;
    }

    if (correct) {

        score += 20;
        xp += 200;

        feedback.innerHTML = `
            <div class="feedback correct">
                ✓ CORRECT

                <p>
                    Good analysis. You identified the security
                    condition correctly.
                </p>

                <button onclick="nextTask()">
                    CONTINUE →
                </button>
            </div>
        `;

    } else {

        feedback.innerHTML = `
            <div class="feedback incorrect">
                ✕ NOT THE BEST RESPONSE

                <p>
                    Review the evidence and try to understand
                    why this activity is suspicious.
                </p>

                <button onclick="retryTask()">
                    TRY AGAIN
                </button>
            </div>
        `;
    }

    updateScore();
}


// ------------------------------------------
// NEXT TASK
// ------------------------------------------

function nextTask() {

    if (currentTask < totalTasks) {

        showTask(currentTask + 1);

    } else {

        completeMission();
    }
}


// ------------------------------------------
// RETRY
// ------------------------------------------

function retryTask() {

    showTask(currentTask);
}


// ------------------------------------------
// HINT
// ------------------------------------------

function showHint() {

    hintsUsed++;

    const hintBox = document.getElementById("hintBox");

    if (!hintBox) {
        return;
    }

    hintBox.style.display = "block";

    hintBox.innerHTML = `
        <div class="hint-content">
            💡 <strong>HINT</strong>

            <p>
                Look carefully at repeated failed authentication
                attempts and unauthorized requests.
            </p>

            <small>
                Hint used: ${hintsUsed}
            </small>
        </div>
    `;

    // Small score reduction
    if (score >= 5) {
        score -= 5;
    }

    updateScore();
}


// ------------------------------------------
// UPDATE TASK LIST
// ------------------------------------------

function updateTaskList() {

    for (let i = 1; i <= totalTasks; i++) {

        const task = document.getElementById("task" + i);

        if (!task) {
            continue;
        }

        task.classList.remove("active");
        task.classList.remove("completed");

        if (i < currentTask) {

            task.classList.add("completed");

            task.innerHTML = `✓ Task ${i}`;

        } else if (i === currentTask) {

            task.classList.add("active");

            task.innerHTML = `● Task ${i}`;

        } else {

            task.innerHTML = `○ Task ${i}`;
        }
    }
}


// ------------------------------------------
// UPDATE PROGRESS
// ------------------------------------------

function updateProgress() {

    const progress = document.getElementById("taskProgress");

    if (!progress) {
        return;
    }

    const percentage =
        ((currentTask - 1) / totalTasks) * 100;

    progress.style.width = percentage + "%";
}


// ------------------------------------------
// UPDATE SCORE
// ------------------------------------------

function updateScore() {

    const scoreElement = document.getElementById("score");

    const xpElement = document.getElementById("xp");

    if (scoreElement) {
        scoreElement.textContent = score;
    }

    if (xpElement) {
        xpElement.textContent = xp;
    }
}


// ------------------------------------------
// MISSION COMPLETE
// ------------------------------------------

function completeMission() {

    const incidentScreen =
        document.getElementById("incidentScreen");

    const completionScreen =
        document.getElementById("completionScreen");

    if (incidentScreen) {
        incidentScreen.style.display = "none";
    }

    if (completionScreen) {

        completionScreen.style.display = "block";

        const finalScore =
            document.getElementById("finalScore");

        const finalXP =
            document.getElementById("finalXP");

        const finalTasks =
            document.getElementById("finalTasks");

        if (finalScore) {
            finalScore.textContent = score + "/100";
        }

        if (finalXP) {
            finalXP.textContent = "+" + xp + " XP";
        }

        if (finalTasks) {
            finalTasks.textContent =
                totalTasks + "/" + totalTasks;
        }
    }

    console.log("Simulation 01 completed.");
}


// ------------------------------------------
// REVIEW MISSION
// ------------------------------------------

function reviewMission() {

    alert(
        "Simulation 01 Review\n\n" +
        "You learned how to identify suspicious " +
        "network activity, analyze evidence, " +
        "determine threat level, and respond to " +
        "a security incident."
    );
}


// ------------------------------------------
// NEXT SIMULATION
// ------------------------------------------

function nextSimulation() {

    alert(
        "Simulation 02 — Phishing Investigation\n\n" +
        "This simulation will be added next."
    );
}


// ------------------------------------------
// PAGE LOAD
// ------------------------------------------

document.addEventListener("DOMContentLoaded", function () {

    updateScore();

    console.log(
        "Cyber Master Simulation 01 loaded."
    );

});
>>>>>>> Stashed changes
