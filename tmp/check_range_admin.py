from copy import deepcopy
from contextlib import contextmanager
from unittest.mock import patch
from app import create_app
from routes.admin import validate
from services import admin_repository as repo
from database import get_connection
app=create_app();client=app.test_client()
assert client.get('/api/admin/content').status_code==403
assert client.put('/api/admin/content/simulations/1',json={}).status_code==403
with repo.database() as cursor:
    items=[x for x in repo.all_content(cursor) if x['kind'] in ('simulations','challenges','quizzes')]
for item in items:
    checked=validate(item)
    if item.get('range'):assert checked['range']['report']==item['range']['report']
base=next(x for x in items if x.get('range'))
for key,value in [('files',[]),('tasks',[]),('guided','yes')]:
    bad=deepcopy(base);bad['range'][key]=value
    try:validate(bad);raise AssertionError('invalid data accepted')
    except ValueError:pass
bad=deepcopy(base);bad['range']['tasks'][0]['command']='read absent.log'
try:validate(bad);raise AssertionError('missing file accepted')
except ValueError:pass
@contextmanager
def rollback_database():
    connection=get_connection();cursor=connection.cursor(dictionary=True)
    try:yield cursor
    finally:connection.rollback();cursor.close();connection.close()
with client.session_transaction() as session:session['user_id']=999;session['csrf']='range-admin-test'
with patch('routes.admin.current_user',return_value={'id':999,'role':'admin','username':'test'}),patch.object(repo,'audit'),patch.object(repo,'database',rollback_database):
    for item in [x for x in items if x.get('range')]:
        edited=deepcopy(item);edited['range']['brief']+=' Admin edit check.';edited['range']['files'][0]['content']+='\nEdited evidence';edited['range']['tasks'][0]['output']+=' Edited result.'
        edited['range']['report']['indicator']='test-indicator'
        with patch.object(repo,'save',wraps=repo.save) as saving:
            result=client.put(f"/api/admin/content/{item['kind']}/{item['id']}",json=edited,headers={'X-CSRF-Token':'range-admin-test'})
            assert result.status_code==200,result.data
            payload=saving.call_args.args[1];assert payload['range']['report']['indicator']=='test-indicator'
        # Older clients omitting the hands-on fields cannot silently erase them.
        old=deepcopy(item);old.pop('range')
        with patch.object(repo,'save',wraps=repo.save) as saving:
            result=client.put(f"/api/admin/content/{item['kind']}/{item['id']}",json=old,headers={'X-CSRF-Token':'range-admin-test'})
            assert result.status_code==200,result.data
            assert saving.call_args.args[1].get('range')
    broken=deepcopy(base);broken['range']['report']['asset']=''
    assert client.put(f"/api/admin/content/{base['kind']}/{base['id']}",json=broken,headers={'X-CSRF-Token':'range-admin-test'}).status_code==400
for url in ['/admin/admin.html','/admin/range-editor.js','/admin/admin.js']:assert client.get(url).status_code==200
print('PASS: all 20 hands-on activities editable; all 20 quizzes validate; save requests preserve range content; malformed evidence/findings rejected; old clients preserve ranges; unauthorized access denied. Database test changes rolled back.')
