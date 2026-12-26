from pathlib import Path
import json,math
import pypdfium2 as pdfium
from pypdf import PdfReader
from PIL import Image, ImageOps, ImageDraw

root=Path('D:/Cyber_Master/tmp/pdfs');out=root/'render';out.mkdir(exist_ok=True)
source=Path('D:/Cyber_Master/output/pdf/Cyber_Master_Project_Report.pdf')
reader=PdfReader(source)
doc=pdfium.PdfDocument(str(source))
for i in range(len(doc)):
    im=doc[i].render(scale=1.4).to_pil().convert('RGB');im.save(out/f'page-{i+1:02}.png')
for start in range(0,len(doc),9):
    sheet=Image.new('RGB',(1050,1554),'#cfcfcf');dr=ImageDraw.Draw(sheet)
    for j in range(start,min(start+9,len(doc))):
        im=Image.open(out/f'page-{j+1:02}.png');im.thumbnail((338,478))
        x=(j-start)%3*350+6;y=(j-start)//3*518+25
        sheet.paste(im,(x,y));dr.text((x,y-18),f'PDF page {j+1}',fill='black')
    sheet.save(out/f'sheet-{start//9+1}.png')
texts=[p.extract_text() for p in reader.pages]
assert len(doc)==62,(len(doc),'unexpected page count')
assert all(len(t)>70 for t in texts)
assert 'HARISHWAR' not in ''.join(texts)
assert 'CAREER ADVANCEMENT' not in ''.join(texts)
assert '13' in ''.join(texts)
print(json.dumps({'pages':len(doc),'bytes':source.stat().st_size,'text_characters':sum(map(len,texts)),'sheets':math.ceil(len(doc)/9),'render_dir':str(out)}))
