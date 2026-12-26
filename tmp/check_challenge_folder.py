from app import create_app
from pathlib import Path
import re
client=create_app().test_client()
for url in ['/challenges.html','/CHALLENGES/challenges.html']+[f'/CHALLENGES/challenge-{i:02}.html' for i in range(1,11)]:
    r=client.get(url);assert r.status_code==200,(url,r.status_code)
    for asset in re.findall(r'(?:src|href)="(/[^"#]+)"',r.text):
        assert client.get(asset).status_code==200,(url,asset)
assert '/CHALLENGES/challenges.html' in client.get('/challenges.html').text
assert len(list(Path('frontend/CHALLENGES').glob('challenge-*.html')))==10
print('PASS: catalog, all 10 challenge pages, old link and linked assets load successfully.')
