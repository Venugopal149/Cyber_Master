from pathlib import Path
for i in range(1,11):
    Path(f'frontend/SIMULATIONS/simulation-{i:02}.html').write_text(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Cyber Master | Simulation {i}</title><style>body{{background:#080f1c;color:white}}</style></head><body><main>Loading simulation...</main><script type="module">
import {{openRange}} from '/js/cyber-range.js';
const mount=document.querySelector('main');
const api=async(path,data)=>{{const r=await fetch('/api/'+path,data===undefined?{{}}:{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify(data)}});const result=await r.json();if(!r.ok)throw Error(result.error||'Request failed');return result;}};
try{{const data=await api('content/simulations');const item=data.items.find(x=>x.position==={i});if(!item?.range)throw Error('Simulation unavailable');openRange({{item,section:mount,list:()=>location.href='simulations.html',api}});}}catch(e){{mount.textContent=e.message;}}
</script></body></html>''',encoding='utf-8')
