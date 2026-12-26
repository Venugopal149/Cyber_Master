from app import create_app
from services.admin_repository import database,all_content
app=create_app();client=app.test_client()
r=client.get('/api/content/quizzes');assert r.status_code==200
items=r.json['items'];assert len(items)==20
assert all(len(x['questions'])==6 for x in items)
assert all('answer' not in q for x in items for q in x['questions'])
assert len({q['prompt'] for x in items for q in x['questions']})==120
for lesson in range(1,11):
    assert len([x for x in items if (x['position']+1)//2==lesson])==2
    assert client.get(f'/lessoon/lesson{lesson}/lesson{lesson}.html').status_code==200
with database() as c: quizzes=all_content(c,'quizzes')
for quiz in quizzes:
    route=f"/api/content/quizzes/{quiz['id']}/submit"
    answers=[q['answer'] for q in quiz['questions']]
    passed=client.post(route,json={'answers':answers});assert passed.status_code==200 and passed.json['passed'],passed.data
    wrong=answers.copy();wrong[0]=1-wrong[0]
    failed=client.post(route,json={'answers':wrong});assert not failed.json['passed']
    assert client.post(route,json={'answers':[]}).status_code==400
    assert not passed.json['saved']
for url in ['/quiz.html','/js/lesson-quizzes.js','/css/lesson-quizzes.css']: assert client.get(url).status_code==200
print('PASS: 20 quizzes; 120 unique questions; two quizzes per lesson; ten working lesson links; all grading, incomplete submissions and answer privacy checks passed.')
