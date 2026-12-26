from pathlib import Path
p=Path('frontend/admin/admin.html');s=p.read_text(encoding='utf-8').replace('<script src="/admin/admin.js">','<script src="/admin/range-editor.js"></script><script src="/admin/admin.js">');p.write_text(s,encoding='utf-8')
p=Path('frontend/admin/admin.js');s=p.read_text(encoding='utf-8');s=s.replace("body.style.whiteSpace='pre-wrap';item.questions.forEach", "body.style.whiteSpace='pre-wrap';if(item.range)rangePreview(workspace,item.range);item.questions.forEach")
s=s.replace("const questions=el('div',undefined,form),editors=[];", "const getRange=['simulations','challenges'].includes(section)?rangeEditor(form,item):()=>null;const questionArea=el('div',undefined,form);questionArea.className='question-editor-area';const questions=el('div',undefined,questionArea),editors=[];")
s=s.replace("button('＋ Add question',()=>addQuestion(),form)","button('＋ Add question',()=>addQuestion(),questionArea)")
s=s.replace("save.disabled=true;try{const payload=", "save.disabled=true;try{const range=getRange();const payload=")
s=s.replace("questions:editors.map(q=>", "range,questions:range?[]:editors.map(q=>")
p.write_text(s,encoding='utf-8')
