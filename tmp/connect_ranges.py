from pathlib import Path
p=Path('frontend/js/managed-learning.js');s=p.read_text(encoding="utf-8");s=s.replace("function open(item){if(kind==='simulations')", "function open(item){if(item.range){import('/js/cyber-range.js').then(module=>module.openRange({item,section,list,api,onComplete:syncScores})).catch(error=>{section.replaceChildren();const back=node('button','← All activities',section);back.onclick=list;node('p','Unable to open range. '+error.message,section);});return;}if(kind==='simulations')");p.write_text(s,encoding="utf-8")

