// Clear the authenticated server session as well as browser identity when signing out.
document.addEventListener('click', async event => {
    const target=event.target.closest('[onclick*="logoutUser"],#logoutBtn');
    if(!target)return;
    event.preventDefault();event.stopImmediatePropagation();
    try {
        const me=await fetch('/api/auth/me').then(r=>r.json());
        const response=await fetch('/api/auth/logout',{method:'POST',headers:{'X-CSRF-Token':me.csrf||''}});
        if(!response.ok)throw Error('Sign out failed. Please try again.');
        ['user','currentUser','loggedInUser','cyberMasterUser','cyberMasterRole','username'].forEach(k=>localStorage.removeItem(k));
        location.href='/login.html';
    }catch(error){alert(error.message);}
},true);
// Published activities are loaded from the server; answers are checked there.
document.addEventListener('DOMContentLoaded', async () => {
    const kind=document.body.dataset.contentKind;
    const api=async(path,data)=>{const response=await fetch('/api/'+path,data===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});const result=await response.json();if(!response.ok)throw Error(result.error||'Unable to load content.');return result;};
    const node=(tag,text,parent)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(parent)parent.append(n);return n;};
    try{const settings=await api('platform/settings');if(settings.announcement){const banner=node('div',settings.name+' · '+settings.announcement);banner.style.cssText='padding:16px;background:#123b48;color:#ecffff;text-align:center';document.body.prepend(banner);}if(!kind){
            const account=await api('auth/me');
            if(account.user&&account.user.role==='admin'){const link=node('a','Open administration →');link.href='/admin/admin.html';link.style.cssText='display:block;padding:16px;text-align:center;background:#123b48;color:#8cffe0';document.body.prepend(link);}
            return;
        }
        async function syncScores(){
            if(kind!=='challenges')return;
            try{const response=await fetch('/api/learner/summary');if(!response.ok)return;const summary=await response.json();const score=document.getElementById('score'),completed=document.getElementById('completed');if(score)score.textContent=summary.modules.challenges.points;if(completed)completed.textContent=summary.modules.challenges.completed;}catch{}
        }
        syncScores();
        const data=await api('content/'+kind),mount=document.querySelector('main')||document.querySelector('.main');if(!mount)return;
        const section=node('section');section.style.cssText='max-width:1000px;margin:24px auto;padding:24px;color:#e8f5ff;background:#0b1929;border:1px solid #2b5366;border-radius:16px;font-family:Segoe UI,Arial,sans-serif';
        // Replace only after a successful load, so connection failures preserve the existing page.
        if(['lessons','labs'].includes(kind))mount.append(section);else { mount.replaceChildren(section); section.style.gridColumn='1 / -1'; section.style.width='100%'; section.style.boxSizing='border-box'; }
        const names={lessons:'Lessons',simulations:'Simulations',challenges:'Challenges',quizzes:'Quizzes',labs:'Practice labs'};
        function list(){
            if(['simulations','challenges'].includes(kind)){
                section.replaceChildren();section.removeAttribute('style');section.className='topic-catalog';
                const intro=node('div',undefined,section);intro.className='topic-summary';
                node('h2','Choose a topic',intro);node('p',data.items.length+' topics available. Choose a card to start practicing.',intro);
                const grid=node('div',undefined,section);grid.className='topic-grid';
                if(!data.items.length)node('p','No published topics yet. Please check back soon.',grid);
                data.items.forEach((item,index)=>{
                    const card=node('article',undefined,grid);card.className='topic-card';
                    const number=node('div',String(index+1).padStart(2,'0'),card);number.className='topic-number';number.setAttribute('aria-hidden','true');
                    const info=node('div',undefined,card);info.className='topic-info';
                    node('h2',item.title,info);node('p',item.description||'Open this topic to practice your skills.',info);
                    const meta=node('div',undefined,info);meta.className='topic-meta';node('span',item.difficulty,meta);node('span',item.points+' points',meta);
                    const b=node('button',kind==='simulations'?'START SIMULATION →':'START CHALLENGE →',info);b.className='topic-start';b.type='button';b.setAttribute('aria-label','Start '+item.title);b.onclick=()=>{if(kind==='challenges'&&item.range&&item.position>=1&&item.position<=10){location.href='/CHALLENGES/challenge-'+String(item.position).padStart(2,'0')+'.html';return;}open(item);section.scrollIntoView({block:'start'});};
                });return;
            }
            section.replaceChildren();node('h1',names[kind],section);node('p','Choose an activity to begin.',section);if(!data.items.length)node('p','No published activities yet. Please check back soon.',section);data.items.forEach(item=>{const card=node('article',undefined,section);card.style.cssText='padding:20px;margin:16px 0;border:1px solid #34566b;border-radius:12px';node('h2',item.title,card);node('p',item.description||'',card);node('p',item.points+' completion points · '+item.difficulty,card);const b=node('button','Open activity →',card);b.style.cssText='padding:12px 20px;cursor:pointer';b.onclick=()=>open(item);});}
        function open(item){if(item.range){import('/js/cyber-range.js').then(module=>module.openRange({item,section,list,api,onComplete:syncScores})).catch(error=>{section.replaceChildren();const back=node('button','← All activities',section);back.onclick=list;node('p','Unable to open range. '+error.message,section);});return;}if(kind==='simulations'){import('/js/simulation-workspace.js').then(module=>module.openSimulation({item,section,list,api})).catch(error=>{section.replaceChildren();const back=node('button','← All simulations',section);back.onclick=list;node('p','Unable to open simulation. '+error.message,section);});return;}section.replaceChildren();if(['simulations','challenges'].includes(kind))section.className='topic-catalog topic-detail';const back=node('button','← All activities',section);back.onclick=list;node('h1',item.title,section);if(item.description)node('p',item.description,section);if(item.objectives)node('p','Objectives: '+item.objectives,section);if(item.instructions)node('p','Instructions: '+item.instructions,section); const body=node('div',item.body,section);body.style.cssText='white-space:pre-wrap;line-height:1.8;margin:24px 0';const form=node('form',undefined,section);const selected=[];item.questions.forEach((q,index)=>{const group=node('fieldset',undefined,form);group.style.cssText='padding:18px;margin:20px 0';node('legend',q.prompt,group);q.choices.forEach((choice,c)=>{const label=node('label',undefined,group);label.style.cssText='display:block;padding:10px';const input=node('input',undefined,label);input.type='radio';input.name='question-'+index;input.required=true;input.onchange=()=>selected[index]=c;label.append(document.createTextNode(' '+choice));});});const submit=node('button',item.questions.length?'Check answers':'Mark lesson complete',form);submit.type='submit';submit.style.cssText='padding:12px 20px;cursor:pointer';const feedback=node('div',undefined,form);feedback.setAttribute('aria-live','polite');form.onsubmit=async event=>{event.preventDefault();submit.disabled=true;try{const result=await api('content/'+item.kind+'/'+item.id+'/submit',{answers:selected});feedback.replaceChildren();node('h3',result.passed?(result.saved?(result.awarded?'Completed · '+result.score+' points saved':'Completed · already recorded'):'Completed · sign in to save progress'):'Review your answers and try again.',feedback);result.results.forEach((r,i)=>node('p',`${i+1}. ${r.correct?'Correct':'Try again'} — ${r.explanation}`,feedback));if(result.passed){syncScores();localStorage.setItem('cyberMasterManagedComplete'+item.kind+item.id,'true');if(kind==='labs')localStorage.setItem('cyberMasterPracticeReady','true');}}catch(error){feedback.textContent=error.message;}finally{submit.disabled=false;}};}
        list();
    }catch(error){const message=node('p','Published content could not be loaded. '+error.message);message.setAttribute('role','status');message.style.cssText='padding:16px;color:#ffd5a3;background:#172637';(document.querySelector('main')||document.body).prepend(message);}
});
