document.addEventListener('DOMContentLoaded', () => {
    const mount = document.querySelector('main') || document.querySelector('.main');
    if (!mount) return;

    const questions = [
        { topic: 'URL Safety', question: 'Which part of a web address is most useful for checking who owns the website?', choices: ['The words before the first dot', 'The main domain name before the final ending', 'The padlock emoji in a message'], answer: 1, explanation: 'Check the real domain name, such as example.com. Scammers often hide it inside long addresses.' },
        { topic: 'Password Security', question: 'Which password choice is the safest?', choices: ['CyberMaster123', 'The same password used for email', 'A unique long passphrase stored in a password manager'], answer: 2, explanation: 'A long, unique passphrase makes it much harder for attackers to reuse a leaked password.' },
        { topic: 'Phishing', question: 'An unexpected email asks you to sign in immediately. What should you do first?', choices: ['Open its link quickly', 'Check the sender and visit the official site yourself', 'Reply with account details'], answer: 1, explanation: 'Do not use a suspicious link. Verify the request through a trusted, official channel.' },
        { topic: 'File Security', question: 'Why would you compare a downloaded file hash with the official hash?', choices: ['To check whether the file has changed', 'To make the file open faster', 'To hide the file name'], answer: 0, explanation: 'Matching hashes give confidence that the file was not changed after the official hash was published.' },
        { topic: 'Incident Response', question: 'What is a safe first action when you suspect a device is infected?', choices: ['Keep working as normal', 'Contain it and report the issue', 'Send the suspicious file to friends'], answer: 1, explanation: 'Contain the risk first, then report it so the correct response can begin.' }
    ];

    const style = document.createElement('style');
    style.textContent = `
      .cm-quiz{max-width:960px;margin:38px auto;padding:0 24px 60px;color:#edf8ff;font-family:Inter,Arial,sans-serif}.cm-quiz *{box-sizing:border-box}.cm-quiz-hero{padding:30px;border-radius:20px;background:linear-gradient(120deg,rgba(0,234,255,.13),rgba(158,72,255,.16));border:1px solid rgba(55,224,255,.25)}.cm-quiz-kicker{font:700 11px monospace;letter-spacing:2px;color:#44edff}.cm-quiz h1{font-size:clamp(30px,5vw,48px);margin:8px 0}.cm-quiz p{color:#abc0cb;line-height:1.65}.cm-progress-wrap{margin:22px 0 16px}.cm-progress-label{display:flex;justify-content:space-between;color:#9fb5c0;font-size:13px}.cm-progress{height:8px;margin-top:8px;border-radius:99px;background:#122530;overflow:hidden}.cm-progress>span{display:block;height:100%;background:linear-gradient(90deg,#39eaff,#8a6cff);transition:.25s}.cm-question{padding:28px;border:1px solid rgba(150,211,230,.2);border-radius:16px;background:#07131b}.cm-topic{color:#52ffa8;font:700 11px monospace;letter-spacing:1.5px}.cm-question h2{font-size:23px;line-height:1.4;margin:9px 0 20px}.cm-answers{display:grid;gap:11px}.cm-answer{text-align:left;padding:15px;border:1px solid rgba(255,255,255,.12);border-radius:10px;background:#0b1b25;color:#e7f3f9;cursor:pointer;font:inherit}.cm-answer:hover{border-color:#42eaff}.cm-answer.correct{border-color:#52ffa8;background:rgba(82,255,168,.12)}.cm-answer.wrong{border-color:#ff6580;background:rgba(255,101,128,.1)}.cm-result{min-height:28px;margin:16px 0;color:#a9bec8}.cm-continue,.cm-retry{padding:12px 17px;border:0;border-radius:8px;background:#52ffa8;color:#071015;font-weight:800;cursor:pointer}.cm-continue{display:none}.cm-summary{text-align:center;padding:38px 24px;border:1px solid rgba(82,255,168,.35);border-radius:18px;background:rgba(82,255,168,.08)}.cm-score{font-size:58px;font-weight:900;color:#52ffa8;margin:10px}.cm-summary a{display:inline-block;margin:10px;padding:11px 16px;border-radius:8px;background:#40e8ff;color:#071015;text-decoration:none;font-weight:800}@media(max-width:650px){.cm-quiz{padding:0 15px 40px}.cm-question{padding:20px}.cm-question h2{font-size:20px}}
    `;
    document.head.append(style);
    mount.innerHTML = `<section class="cm-quiz"><header class="cm-quiz-hero"><div class="cm-quiz-kicker">MAIN QUIZ • OVERALL KNOWLEDGE CHECK</div><h1>Cyber Master Assessment</h1><p>This is a larger quiz covering several topics. Complete it after lessons to check your overall understanding before moving into hands-on practice.</p></header><div id="cm-quiz-content"></div></section>`;
    const content = document.getElementById('cm-quiz-content'); let current = 0; let score = 0;
    function renderQuestion() {
        const item = questions[current];
        content.innerHTML = `<div class="cm-progress-wrap"><div class="cm-progress-label"><span>Question ${current + 1} of ${questions.length}</span><span>${Math.round((current / questions.length) * 100)}% complete</span></div><div class="cm-progress"><span style="width:${(current / questions.length) * 100}%"></span></div></div><section class="cm-question"><div class="cm-topic">${item.topic.toUpperCase()}</div><h2>${item.question}</h2><div class="cm-answers">${item.choices.map((choice,index)=>`<button class="cm-answer" data-answer="${index}">${String.fromCharCode(65 + index)}. ${choice}</button>`).join('')}</div><div class="cm-result" aria-live="polite"></div><button class="cm-continue">${current === questions.length - 1 ? 'See my result' : 'Next question →'}</button></section>`;
        content.querySelectorAll('.cm-answer').forEach(button => button.addEventListener('click', () => {
            const choice = Number(button.dataset.answer); const correct = choice === item.answer;
            content.querySelectorAll('.cm-answer').forEach(answer => answer.disabled = true);
            button.classList.add(correct ? 'correct' : 'wrong'); content.querySelectorAll('.cm-answer')[item.answer].classList.add('correct');
            if (correct) score += 1;
            content.querySelector('.cm-result').textContent = `${correct ? 'Correct.' : 'Not quite.'} ${item.explanation}`;
            const next = content.querySelector('.cm-continue'); next.style.display = 'inline-block'; next.addEventListener('click', () => { current += 1; current < questions.length ? renderQuestion() : renderSummary(); });
        }));
    }
    function renderSummary() {
        const percent = Math.round((score / questions.length) * 100); localStorage.setItem('cyberMasterMainQuizScore', String(percent));
        content.innerHTML = `<section class="cm-summary"><div class="cm-quiz-kicker">ASSESSMENT COMPLETE</div><h2>Your result</h2><div class="cm-score">${percent}%</div><p>You answered ${score} of ${questions.length} questions correctly.</p><p>${percent >= 70 ? 'You are ready to strengthen these skills in the Practice Lab.' : 'Review your lessons and retry whenever you are ready.'}</p><a href="practice-lab.html">Go to Practice Lab →</a><br><button class="cm-retry" id="cm-retry">Try again</button></section>`;
        document.getElementById('cm-retry').addEventListener('click', () => { current = 0; score = 0; renderQuestion(); });
    }
    renderQuestion();
});
