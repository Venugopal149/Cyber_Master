import json
from pathlib import Path
p=Path('Backend/content_seed.json');seed=json.loads(p.read_text(encoding='utf-8'))
sims=[x for x in seed if x['kind']=='simulations']; challenges=[x for x in seed if x['kind']=='challenges']
# Match each established challenge title to its relevant evidence type.
import copy
mapping=[1,3,2,0,6,9,1,5,4,8]
for i,(challenge,index) in enumerate(zip(challenges,mapping)):
    spec=copy.deepcopy(sims[index]['range']);spec['guided']=False;spec['brief']=spec['brief'].replace('Advanced incident exercise:','Independent investigation:')
    if i==0:
        # URL investigation variant: identify the malicious destination and quarantine the message.
        spec['files'][0]['content']=spec['files'][0]['content'].replace('alex submitted credentials at 09:22','alex did not submit credentials; clicked=false')
        spec['tasks'][5]={'id':'recover','label':'Block the confirmed malicious destination','command':'block payroll-check.invalid','output':'Malicious destination blocked in the simulated gateway.'}
        spec['debrief']='The real destination is payroll-check.invalid. Quarantine the message and block the destination; the evidence shows no credential submission.'
    if i==7:
        spec['files']=[{'name':'access.csv','content':'user=contractor-7 status=departed role=admin service=design-portal\nuser=editor-2 status=active role=editor approved=true\npolicy=least-privilege'}, {'name':'baseline.txt','content':'Departed users must have sessions and roles removed. Retain access audit evidence.'}]
        spec['tasks']=[{'id':'read','label':'Inspect the access audit','command':'read access.csv','output':spec['files'][0]['content']},{'id':'identify','label':'Identify the excessive privilege','command':'identify admin','output':'Departed account retains administrator privilege.'},{'id':'asset','label':'Identify the account to remediate','command':'asset contractor-7','output':'Affected account recorded.'},{'id':'preserve','label':'Preserve the access audit','command':'preserve access.csv','output':'Access audit preserved.'},{'id':'contain','label':'Revoke the departed account session','command':'revoke contractor-7','output':'Sessions revoked.'},{'id':'recover','label':'Remove the excessive role','command':'remove-role contractor-7 admin','output':'Admin role removed; active editor unchanged.'},{'id':'verify','label':'Verify least privilege','command':'verify','output':'PASS: departed account blocked; active editor remains available.'}]
        spec['report']={'indicator':'admin','asset':'contractor-7'};spec['debrief']='The departed contractor retained admin access. Revoke sessions and remove the unnecessary role while preserving audit evidence.';spec['brief']='Independent investigation: remove stale access from a departed contractor while preserving legitimate access.'
    challenge['range']=spec;challenge['body']=spec['brief'];challenge['description']='Hands-on investigation: '+challenge['title']
p.write_text(json.dumps(seed,indent=2)+'\n',encoding='utf-8')
