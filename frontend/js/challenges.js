document.addEventListener("DOMContentLoaded", () => {
    const tasks = [
        ["Which URL is suspicious?", ["https://accounts.example.com", "https://example.com.verify-account.invalid/login"], 1, "Read the hostname: the second address belongs to verify-account.invalid.", 10],
        ["Which password practice is strongest?", ["Reuse a password with a number added", "Use a unique random password stored in a password manager"], 1, "Unique passwords prevent one breach from compromising other accounts.", 10],
        ["A downloaded file has a different SHA-256 hash from the publisher's hash. What should you do?", ["Do not run it; obtain a verified copy", "Rename it and open it"], 0, "A different hash means the bytes differ; verify the source before opening.", 15],
        ["Which action reduces exposure on a home router?", ["Enable remote administration for everyone", "Update firmware and disable unused remote access"], 1, "Updates fix known weaknesses; disabling unused access reduces exposure.", 15],
        ["Hundreds of failed sign-ins target one account in a minute. What is the likely threat?", ["A brute-force password attack", "A routine backup"], 0, "Repeated failed guesses are a common sign of a brute-force attack.", 20],
        ["A workstation shows a ransomware demand. What is the first response?", ["Keep it connected and delete the message", "Isolate it from the network and notify the security team"], 1, "Isolation limits spread while the response team investigates.", 20]
    ];
    let done;
    try { done = JSON.parse(localStorage.getItem("cyberMasterChallengeIds") || "[]"); } catch { done = []; }
    if (!Array.isArray(done)) done = [];
    done = [...new Set(done.filter(id => Number.isInteger(id) && id >= 0 && id < tasks.length))];
    const update = () => {
        const score = done.reduce((sum, id) => sum + tasks[id][4], 0);
        document.getElementById("score").textContent = score;
        document.getElementById("completed").textContent = done.length;
        localStorage.setItem("cyberMasterChallengeIds", JSON.stringify(done));
        localStorage.setItem("cyberMasterChallengeScore", score);
        localStorage.setItem("cyberMasterChallengesCompleted", done.length);
    };
    const dialog = document.createElement("dialog");
    dialog.style.cssText = "max-width:560px;width:90%;padding:28px;border:1px solid #36dff5;border-radius:16px;background:#091923;color:#edfaff";
    document.body.append(dialog);
    document.querySelectorAll(".challenge-btn").forEach(button => {
        button.addEventListener("click", () => {
            const id = Number(button.dataset.challenge) - 1;
            const task = tasks[id];
            dialog.replaceChildren();
            const heading = document.createElement("h2");
            heading.textContent = `Challenge ${id + 1}`;
            const question = document.createElement("p");
            question.textContent = task[0];
            const feedback = document.createElement("p");
            feedback.setAttribute("aria-live", "polite");
            dialog.append(heading, question);
            task[1].forEach((label, index) => {
                const answer = document.createElement("button");
                answer.textContent = label;
                answer.style.cssText = "display:block;width:100%;margin:12px 0;padding:14px;text-align:left;cursor:pointer";
                answer.addEventListener("click", () => {
                    if (index !== task[2]) { feedback.textContent = "Try again. " + task[3]; return; }
                    const alreadyDone = done.includes(id);
                    if (!alreadyDone) done.push(id);
                    update();
                    feedback.textContent = (alreadyDone ? "Correct. Already completed. " : `Correct! +${task[4]} points. `) + task[3];
                });
                dialog.append(answer);
            });
            const close = document.createElement("button");
            close.textContent = "Close";
            close.addEventListener("click", () => dialog.close());
            dialog.append(feedback, close);
            dialog.showModal();
        });
    });
    update();
});
