/* Read aloud with translation into the selected language. */
(() => {
    'use strict';
    const pagePath = location.pathname.toLowerCase();
    if (pagePath.includes('/admin/') || pagePath.includes('/simulations/') ||
        pagePath.endsWith('/challenges.html') ||
        ['simulations', 'challenges'].includes(document.body?.dataset.contentKind)) return;
    const languages = [ ['en-IN','English'], ['kn-IN','ಕನ್ನಡ / Kannada'], ['hi-IN','हिन्दी / Hindi'], ['ta-IN','தமிழ் / Tamil'], ['te-IN','తెలుగు / Telugu'] ];
    const synth = window.speechSynthesis;
    let panel, status, play, pause, stop, language, voiceSelect, speed, transcript;
    let generation = 0, current = null, reading = false;
    let offlineModule, offlineEngine, audioContext, audioSource, offlineActive = false;
    const AudioContextClass = window.AudioContext || window.webkitAudioContext;
    async function speakOffline(text, selected, token, onEnd) {
        try {
            const resume = audioContext.resume();
            if (!offlineModule) offlineModule = import('/vendor/espeak/espeak-ng.js').then(m => m.default()).catch(error => {offlineModule=null;throw error;});
            const module = await offlineModule;
            await resume;
            if (token !== generation) return;
            if (!offlineEngine) offlineEngine = new module.eSpeakNGWorker();
            offlineEngine.set_voice(selected.espeakVoice||selected.lang.split('-')[0]);
            offlineEngine.set_rate(Math.round(175 * Number(speed.value)));
            const samples=[];let length=0;
            // Plain text only: prevent lesson text being interpreted as speech markup.
            const plain = text.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
            offlineEngine.synthesize(plain, data => {if(data && data.length){const copy=Int16Array.from(data);samples.push(copy);length+=copy.length;}});
            if(token !== generation)return;
            if(!length){onEnd();return;}
            const buffer=audioContext.createBuffer(1,length,22050), channel=buffer.getChannelData(0);
            let offset=0;for(const chunk of samples){for(let i=0;i<chunk.length;i++)channel[offset++]=chunk[i]/32768;}
            const source=audioContext.createBufferSource();source.buffer=buffer;source.connect(audioContext.destination);audioSource=source;
            source.onended=()=>{if(token===generation){audioSource=null;onEnd();}};
            source.start();
        } catch(error) {if(token===generation)cancel('Offline voice could not load. Refresh the page and try again.');}
    }
    const button = (label, id) => { const n=document.createElement('button');n.type='button';n.textContent=label;n.id=id;return n; };
    const note = text => { status.textContent=text; };
    const storageGet = key => { try{return localStorage.getItem(key);}catch{return null;} };
    const storageSet = (key,value) => { try{localStorage.setItem(key,value);}catch{} };
    function cancel(message='Stopped.') {
        generation++;reading=false;current=null;
        if(synth)synth.cancel();
        if(audioSource){audioSource.onended=null;try{audioSource.stop();}catch{}audioSource=null;}
        offlineActive=false;
        pause.textContent='Pause';pause.disabled=true;stop.disabled=true;
        if(message)note(message);
    }
    function voices() {
        const prefix=language.value.split('-')[0];
        const native=synth?synth.getVoices().filter(v=>v.lang.toLowerCase().split(/[-_]/)[0]===prefix):[];
        if(AudioContextClass){for(const [variant,label] of [['m3','Male'],['f3','Female']])native.push({voiceURI:'cm-espeak-'+prefix+'-'+variant,name:languages.find(l=>l[0]===language.value)[1]+' · '+label+' (offline)',lang:language.value,bundled:true,espeakVoice:prefix+'+'+variant});}
        return native;
    }
    function refreshVoices() {
        voiceSelect.replaceChildren();const available=voices();
        available.forEach(voice=>{const option=document.createElement('option');option.value=voice.voiceURI;option.textContent=voice.name;voiceSelect.append(option);});
        if(!available.length){const option=document.createElement('option');option.textContent='No matching voice installed';voiceSelect.append(option);}
        const preferred=storageGet('cmVoiceName:'+language.value);
        if(available.some(v=>v.voiceURI===preferred))voiceSelect.value=preferred;
        else if(available.some(v=>v.lang.toLowerCase()===language.value.toLowerCase()))voiceSelect.value=available.find(v=>v.lang.toLowerCase()===language.value.toLowerCase()).voiceURI;
        play.disabled=!available.length;voiceSelect.disabled=!available.length;
        if(!synth&&!AudioContextClass)note('Read aloud is unavailable in this browser.');
        else if(!available.length)note('No '+languages.find(l=>l[0]===language.value)[1]+' voice is available. Add that language’s speech voice in your device settings, then reload.');
        else if(!reading)note('Ready. Translates into the selected language before reading. Translation requires internet.');
    }
    function contentText() {
        const source=document.querySelector('[data-voice-content]')||document.querySelector('main')||document.querySelector('.main')||document.querySelector('.lesson-content')||document.querySelector('article');
        if(!source)return '';
        const clone=source.cloneNode(true);
        // Use computed visibility on the live DOM: hidden quiz answers must stay hidden.
        const originals=[source,...source.querySelectorAll('*')], copies=[clone,...clone.querySelectorAll('*')];
        originals.forEach((node,index)=>{
            if(!copies[index])return;
            const style=getComputedStyle(node);
            if(style.display==='none'||style.visibility==='hidden'||node.hidden||node.getAttribute('aria-hidden')==='true')copies[index].setAttribute('data-cm-skip','');
        });
        clone.querySelectorAll('[data-cm-skip],script,style,nav,footer,button,select,textarea,input,[data-voice-ignore],#cm-voice-panel').forEach(n=>n.remove());
        clone.querySelectorAll('p,h1,h2,h3,h4,li,legend,label,div,br,tr').forEach(n=>{n.append(document.createTextNode('\n'));});
        return (clone.textContent||'').replace(/[ \t]+/g,' ').replace(/\n\s*\n/g,'\n').trim();
    }
    function chunks(text,limit=180) {
        const result=[];
        for(const paragraph of text.split(/\n+/)){
            let rest=paragraph.trim();
            while(rest.length>limit){let end=rest.lastIndexOf(' ',limit);if(end<limit/3)end=limit;result.push(rest.slice(0,end));rest=rest.slice(end).trim();}
            if(rest)result.push(rest);
        }
        return result;
    }
    function read() {
        const selected=voices().find(v=>v.voiceURI===voiceSelect.value)||voices()[0];
        if(!selected){refreshVoices();return;}
        const selection=window.getSelection();const text=(selection && !panel.contains(selection.anchorNode) ? selection.toString().trim() : '')||contentText();if(!text){note('Open a lesson or quiz to read its content.');return;}
        cancel('');const token=generation;const parts=chunks(text);let index=0;reading=true;
        pause.disabled=false;stop.disabled=false;
        storageSet('cmVoiceName:'+language.value,selected.voiceURI);
        offlineActive=!!selected.bundled;
        if(offlineActive&&!audioContext)audioContext=new AudioContextClass();
        if(offlineActive)audioContext.resume().catch(()=>{});
        async function next(){
            if(token!==generation)return;
            if(index>=parts.length){reading=false;current=null;pause.disabled=true;stop.disabled=true;note('Finished reading.');return;}
            let passage=parts[index];
            if(language.value!=='en-IN'){
                note('Translating into '+languages.find(l=>l[0]===language.value)[1]+'…');
                try{
                    const response=await fetch('/api/voice/translate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:passage,target:language.value.split('-')[0]})});
                    const result=await response.json();if(!response.ok||!result.text)throw Error(result.error||'Translation unavailable.');
                    if(token!==generation)return;passage=result.text;
                }catch(error){if(token===generation)cancel('Translation unavailable. Check your internet connection and try again.');return;}
            }
            if(token!==generation)return;
            transcript.textContent=passage;if(selected.bundled){note('Reading with offline voice · '+(index+1)+' of '+parts.length);index++;speakOffline(passage,selected,token,next);return;}
            const utterance=new SpeechSynthesisUtterance(passage);index++;current=utterance;
            utterance.onboundary=event=>{if(token!==generation)return;const text=utterance.text,start=event.charIndex,end=start+(event.charLength||text.slice(start).match(/^\S*/)[0].length||1);const mark=document.createElement('mark');mark.textContent=text.slice(start,end);transcript.replaceChildren(document.createTextNode(text.slice(0,start)),mark,document.createTextNode(text.slice(end)));};utterance.voice=selected;utterance.lang=selected.lang;utterance.rate=Number(speed.value);
            utterance.onstart=()=>{if(token===generation)note('Reading · '+index+' of '+parts.length);};
            utterance.onend=()=>{if(token===generation)next();};
            utterance.onerror=event=>{if(token!==generation)return;cancel('Unable to play this voice ('+event.error+'). Choose another available voice.');};
            synth.speak(utterance);
        }
        next();
    }
    function mount() {
        if(document.getElementById('cm-voice-panel'))return;
        panel=document.createElement('section');panel.id='cm-voice-panel';panel.setAttribute('aria-label','Read aloud');panel.dataset.voiceIgnore='true';
        const heading=document.createElement('strong');heading.textContent='🔊 Read aloud';panel.append(heading);
        const fields=document.createElement('div');fields.className='cm-voice-fields';panel.append(fields);
        const field=(label,input)=>{const wrap=document.createElement('label');wrap.append(document.createTextNode(label+' '),input);fields.append(wrap);return input;};
        language=field('Voice language',document.createElement('select'));language.id='cm-voice-language';
        languages.forEach(([code,label])=>{const option=document.createElement('option');option.value=code;option.textContent=label;language.append(option);});
        const saved=storageGet('cmVoiceLanguage');if(languages.some(l=>l[0]===saved))language.value=saved;
        voiceSelect=field('Voice',document.createElement('select'));voiceSelect.id='cm-voice-name';
        speed=field('Speed',document.createElement('select'));speed.id='cm-voice-speed';
        [['0.75','Slow'],['1','Normal'],['1.25','Fast'],['1.5','Faster']].forEach(([value,label])=>{const o=document.createElement('option');o.value=value;o.textContent=label;speed.append(o);});
        speed.value=['0.75','1','1.25','1.5'].includes(storageGet('cmVoiceSpeed'))?storageGet('cmVoiceSpeed'):'1';
        const controls=document.createElement('div');controls.className='cm-voice-controls';panel.append(controls);
        play=button('▶ Read selection / lesson','cm-voice-play');pause=button('Pause','cm-voice-pause');stop=button('Stop','cm-voice-stop');controls.append(play,pause,stop);pause.disabled=true;stop.disabled=true;
        transcript=document.createElement('div');transcript.id='cm-voice-transcript';transcript.textContent='The current passage appears here while reading. Select lesson text to read only that part.';panel.append(transcript);status=document.createElement('p');status.id='cm-voice-status';status.setAttribute('role','status');status.setAttribute('aria-live','polite');panel.append(status);
        const main=document.querySelector('main')||document.querySelector('.main')||document.querySelector('article');
        if(main)main.prepend(panel);else document.body.append(panel);
        play.onclick=read;pause.onclick=()=>{if(!reading)return;if(offlineActive){if(audioContext.state==='suspended'){audioContext.resume();pause.textContent='Pause';note('Reading resumed.');}else{audioContext.suspend();pause.textContent='Resume';note('Paused.');}return;}if(synth.paused){synth.resume();pause.textContent='Pause';note('Reading resumed.');}else{synth.pause();pause.textContent='Resume';note('Paused.');}};
        stop.onclick=()=>cancel();
        language.onchange=()=>{cancel('');storageSet('cmVoiceLanguage',language.value);refreshVoices();};
        voiceSelect.onchange=()=>{cancel('');storageSet('cmVoiceName:'+language.value,voiceSelect.value);refreshVoices();};
        speed.onchange=()=>{cancel('Speed changed. Select Read from start to begin.');storageSet('cmVoiceSpeed',speed.value);};
        if(synth)synth.addEventListener('voiceschanged',refreshVoices);
        refreshVoices();
        if(main)new MutationObserver(records=>{if(records.every(record=>panel.contains(record.target)))return;if(reading)cancel('Content changed. Select Read from start to read the current activity.');}).observe(main,{childList:true,subtree:true,characterData:true,attributes:true,attributeFilter:['class','hidden','aria-hidden','style']});
        window.addEventListener('pagehide',()=>cancel(''));
    }
    if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',mount);else mount();
})();
