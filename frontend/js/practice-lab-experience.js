document.addEventListener('DOMContentLoaded', () => {
    const mount = document.querySelector('main') || document.querySelector('.main');
    if (!mount) return;

    const style = document.createElement('style');
    style.textContent = `
      .cm-lab { max-width: 1180px; margin: 36px auto; padding: 0 24px 56px; color:#eaf7ff; font-family:Inter,Arial,sans-serif; }
      .cm-lab *, .cm-lab *:before, .cm-lab *:after { box-sizing:border-box; }
      .cm-lab-hero { padding:28px; border:1px solid rgba(0,234,255,.24); border-radius:20px; background:linear-gradient(120deg,rgba(0,234,255,.11),rgba(117,43,255,.13)); box-shadow:0 20px 55px rgba(0,0,0,.24); }
      .cm-eyebrow { color:#38e8ff; font:700 11px monospace; letter-spacing:2px; }
      .cm-lab h1 { margin:8px 0 10px; font-size:clamp(28px,5vw,46px); } .cm-lab p { color:#a9bbc7; line-height:1.65; }
      .cm-lab-grid { display:grid; grid-template-columns:270px 1fr; gap:20px; margin-top:20px; }
      .cm-lab-path, .cm-workbench { background:#07131b; border:1px solid rgba(104,192,225,.18); border-radius:16px; padding:18px; }
      .cm-lab-path h2, .cm-workbench h2 { margin:0 0 15px; font-size:15px; }
      .cm-step { width:100%; text-align:left; padding:13px; margin:8px 0; border:1px solid transparent; background:rgba(255,255,255,.025); color:#b5c7d1; border-radius:10px; cursor:pointer; }
      .cm-step:hover, .cm-step.active { color:white; border-color:#19d9f0; background:rgba(0,234,255,.1); } .cm-step.done:after { content:' ✓'; color:#52ffa8; }
      .cm-card { min-height:320px; padding:8px; } .cm-card h3 { margin:8px 0; font-size:23px; } .cm-scenario { padding:16px; margin:18px 0; border-left:3px solid #ffb21a; background:rgba(255,178,26,.08); border-radius:8px; color:#d7e2e8; }
      .cm-options { display:grid; gap:10px; } .cm-option { text-align:left; padding:14px; border-radius:10px; border:1px solid rgba(255,255,255,.12); color:#dcebf3; background:#0b1b25; cursor:pointer; }
      .cm-option:hover { border-color:#38e8ff; } .cm-option.good { border-color:#52ffa8; background:rgba(82,255,168,.12); } .cm-option.bad { border-color:#ff5d72; background:rgba(255,93,114,.1); }
      .cm-feedback { min-height:26px; margin-top:14px; color:#a9bbc7; } .cm-next { display:none; margin-top:12px; padding:11px 15px; color:#061015; background:#52ffa8; border:0; border-radius:8px; font-weight:800; cursor:pointer; }
      .cm-ready { display:none; margin-top:20px; padding:17px; border-radius:12px; background:rgba(82,255,168,.1); border:1px solid rgba(82,255,168,.35); } .cm-ready a { display:inline-block; margin-top:9px; padding:10px 14px; background:#52ffa8; color:#061015; border-radius:8px; font-weight:800; text-decoration:none; }
      @media(max-width:760px){.cm-lab{padding:0 15px 40px}.cm-lab-grid{grid-template-columns:1fr}.cm-lab-hero{padding:22px}}
    `;
    document.head.append(style);

    const labs = [
      { title:'Spot the phishing link', tag:'URL CHECK', scenario:'You receive an urgent “account locked” message. Its button points to secure-payments-login.example.net.', options:['Open the link because it begins with “secure”','Check the domain carefully and report the message','Reply with your password to verify the account'], correct:1, note:'The wording can look convincing. The unexpected domain is the warning sign.' },
      { title:'Choose a safer password', tag:'PASSWORD HYGIENE', scenario:'You are creating an account for a learning platform that holds your progress and certificates.', options:['CyberMaster123','A unique, long passphrase saved in a password manager','The same password used for your email'], correct:1, note:'Unique passphrases reduce the damage if any one service is breached.' },
      { title:'Read the security alert', tag:'ALERT TRIAGE', scenario:'Your device reports: “Unknown executable downloaded from an email attachment.” What is the safest first action?', options:['Run it to see what it does','Disconnect it from sensitive accounts and report/quarantine it','Forward it to friends so they can check'], correct:1, note:'Contain first. Do not execute an unknown attachment.' }
    ];
    let current = 0;
    const completed = new Set();
    mount.innerHTML = `<section class="cm-lab"><div class="cm-lab-hero"><div class="cm-eyebrow">PRACTICE LAB • PREPARE BEFORE THE SIMULATION</div><h1>Build your security instincts</h1><p>Practice short, guided decisions with explanations. When you finish the warm-up, move into a simulation room and apply the same thinking in a safe challenge environment.</p></div><div class="cm-lab-grid"><aside class="cm-lab-path"><h2>Practice path</h2>${labs.map((lab,index)=>`<button class="cm-step ${index===0?'active':''}" data-step="${index}">${index+1}. ${lab.tag}</button>`).join('')}</aside><div class="cm-workbench"><div id="cm-lab-card" class="cm-card"></div><div id="cm-ready" class="cm-ready"><strong>Practice complete — simulation unlocked.</strong><br><span>You are ready to apply these skills in a realistic, guided room.</span><br><a href="simulations.html">Enter Simulation Rooms →</a></div></div></div></section>`;
    const card = document.getElementById('cm-lab-card');
    const ready = document.getElementById('cm-ready');
    const render = () => {
      const lab = labs[current];
      document.querySelectorAll('.cm-step').forEach((step,index)=>step.classList.toggle('active', index===current));
      card.innerHTML = `<div class="cm-eyebrow">${lab.tag}</div><h3>${lab.title}</h3><div class="cm-scenario">${lab.scenario}</div><div class="cm-options">${lab.options.map((option,index)=>`<button class="cm-option" data-choice="${index}">${String.fromCharCode(65+index)}. ${option}</button>`).join('')}</div><div class="cm-feedback" aria-live="polite"></div><button class="cm-next">Continue practice →</button>`;
      card.querySelectorAll('.cm-option').forEach(button => button.addEventListener('click', () => {
        const choice = Number(button.dataset.choice); const correct = choice === lab.correct;
        card.querySelectorAll('.cm-option').forEach(option => option.disabled = true);
        button.classList.add(correct ? 'good' : 'bad');
        card.querySelectorAll('.cm-option')[lab.correct].classList.add('good');
        card.querySelector('.cm-feedback').textContent = correct ? `Correct. ${lab.note}` : `Not quite. ${lab.note}`;
        completed.add(current); document.querySelectorAll('.cm-step')[current].classList.add('done');
        const next = card.querySelector('.cm-next'); next.style.display = 'inline-block';
        if (completed.size === labs.length) { localStorage.setItem('cyberMasterPracticeReady', 'true'); ready.style.display = 'block'; }
        next.addEventListener('click', () => { current = (current + 1) % labs.length; render(); });
      }));
    };
    document.querySelectorAll('.cm-step').forEach(button => button.addEventListener('click', () => { current = Number(button.dataset.step); render(); }));
    if (localStorage.getItem('cyberMasterPracticeReady') === 'true') { labs.forEach((_,index)=>completed.add(index)); document.querySelectorAll('.cm-step').forEach(step=>step.classList.add('done')); ready.style.display='block'; }
    render();
});
