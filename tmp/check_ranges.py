from app import create_app
from services.admin_repository import database,all_content
app=create_app(); client=app.test_client()
for kind in ('simulations','challenges'):
    response=client.get('/api/content/'+kind)
    assert response.status_code==200,response.data
    items=response.json['items']; assert len(items)==10,(kind,len(items))
    assert all(x.get('range') for x in items)
    with database() as c: originals=all_content(c,kind)
    for item in originals:
        route=f"/api/content/{kind}/{item['id']}"
        bad=client.post(route+'/submit',json={'commands':[],'report':{}})
        assert bad.status_code==200 and not bad.json['passed']
        commands=[]
        skip=client.post(route+'/command',json={'commands':[],'command':'verify'})
        assert not skip.json['accepted']
        for i,task in enumerate(item['range']['tasks']):
            result=client.post(route+'/command',json={'command':task['command'],'commands':commands})
            assert result.status_code==200 and result.json['accepted'],result.data
            assert result.json['completed']==i+1
            commands.append(task['command'])
        wrong=client.post(route+'/submit',json={'commands':commands,'report':{'asset':'wrong','indicator':'wrong'}})
        assert not wrong.json['passed']
        done=client.post(route+'/submit',json={'commands':commands,'report':item['range']['report']})
        assert done.status_code==200 and done.json['passed'],done.data
        assert not done.json['saved']
    print(kind+': 10 catalog entries; all ordered actions, invalid submissions and completion verified')
print('PASS: all 20 incident flows; guest testing did not award account points.')
