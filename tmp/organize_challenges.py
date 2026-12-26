from pathlib import Path
import re
root=Path('frontend'); folder=root/'CHALLENGES';folder.mkdir(exist_ok=True)
source=root/'challenges.html'
s=source.read_text(encoding='utf-8').replace('href="css/challenges.css"','href="/css/challenges.css"').replace('href="dashboard.html"','href="/dashboard.html"').replace('Test your cybersecurity knowledge by solving\n            security questions and practical problems.','Investigate evidence, resolve security incidents, and submit your findings.')
(folder/'challenges.html').write_text(s,encoding='utf-8')
for i in range(1,11):
    s=(root/f'SIMULATIONS/simulation-{i:02}.html').read_text(encoding='utf-8').replace(f'Simulation {i}',f'Challenge {i}').replace('Loading simulation','Loading challenge').replace("api('content/simulations')","api('content/challenges')").replace('Simulation unavailable','Challenge unavailable').replace("location.href='simulations.html'","location.href='challenges.html'")
    (folder/f'challenge-{i:02}.html').write_text(s,encoding='utf-8')
# Keep old bookmarks working while navigation uses the new folder.
source.write_text('''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=/CHALLENGES/challenges.html"><title>Cyber Master | Challenges</title><script>location.replace('/CHALLENGES/challenges.html'+location.search+location.hash);</script></head><body><a href="/CHALLENGES/challenges.html">Open Challenges</a></body></html>''',encoding='utf-8')
for name in ['dashboard.html','index.html','reports.html','admin/admin.html','js/dashboard.js']:
    p=root/name;s=p.read_text(encoding='utf-8');s=re.sub(r'(?<![\w/])/?challenges\.html','/CHALLENGES/challenges.html',s);p.write_text(s,encoding='utf-8')
p=root/'js/managed-learning.js';s=p.read_text(encoding='utf-8');s=s.replace("b.onclick=()=>{open(item);section.scrollIntoView({block:'start'});};", "b.onclick=()=>{if(kind==='challenges'&&item.range&&item.position>=1&&item.position<=10){location.href='/CHALLENGES/challenge-'+String(item.position).padStart(2,'0')+'.html';return;}open(item);section.scrollIntoView({block:'start'});};");p.write_text(s,encoding='utf-8')
print('Created CHALLENGES catalog and 10 challenge pages; updated navigation and old bookmarks.')
