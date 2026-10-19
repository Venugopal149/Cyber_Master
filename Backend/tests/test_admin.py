"""Run MySQL integration checks with CYBER_TEST_MYSQL=1; all writes roll back."""
import os
import unittest
from contextlib import contextmanager
from unittest.mock import patch
from app import create_app
from database import get_connection
from routes.admin import validate

class ValidationTests(unittest.TestCase):
    def test_invalid_input(self):
        for payload in [None,[],{},dict(kind='unknown')]:
            with self.assertRaises(ValueError):validate(payload)

    def test_public_registration_cannot_promote(self):
        client=create_app().test_client()
        with patch('app.register_user',return_value=dict(id=4,role='user')) as register, patch('app.analyze_password',return_value={'score':100}):
            response=client.post('/api/auth/register',json=dict(username='Learner',email='learner@example.com',password='secret',role='admin'))
            self.assertEqual(response.status_code,201)
            self.assertEqual(register.call_args.args[3],'user')

@unittest.skipUnless(os.getenv('CYBER_TEST_MYSQL')=='1','Set CYBER_TEST_MYSQL=1 to run rollback-only database tests')
class MySQLAdminTests(unittest.TestCase):
    def setUp(self):
        self.connection=get_connection()
        self.connection.start_transaction()
        cursor=self.connection.cursor(dictionary=True)
        cursor.execute("SELECT id FROM users WHERE role='admin' ORDER BY id LIMIT 1")
        self.uid=cursor.fetchone()['id'];cursor.close()
        @contextmanager
        def transaction():
            cursor=self.connection.cursor(dictionary=True)
            try:yield cursor
            finally:cursor.close()
        self.storage=patch('services.admin_repository.database',transaction);self.storage.start()
        self.app=create_app();self.app.config.update(TESTING=True,SECRET_KEY='test-only')
        self.client=self.app.test_client()
        with self.client.session_transaction() as session:session['user_id']=self.uid
        self.headers={'X-CSRF-Token':self.client.get('/api/admin/me').json['csrf']}

    def tearDown(self):
        self.storage.stop();self.connection.rollback();self.connection.close()

    def payload(self,kind='challenges',status='draft'):
        return dict(kind=kind,title='Temporary admin integration check',body='A scenario',status=status,points=25,position=0,
                    questions=[dict(prompt='Choose',choices=['A','B'],answer=1,explanation='B is correct')])

    def test_every_content_kind_publish_grade_remove(self):
        for kind in ('lessons','simulations','challenges','quizzes','labs'):
            payload=self.payload(kind)
            self.assertEqual(self.client.post('/api/admin/content',json=payload).status_code,403)
            response=self.client.post('/api/admin/content',json=payload,headers=self.headers)
            self.assertEqual(response.status_code,200,response.json)
            item_id=response.json['id'];path=f'/api/admin/content/{kind}/{item_id}';submit=f'/api/content/{kind}/{item_id}/submit'
            self.assertEqual(self.client.post(submit,json={'answers':[1]}).status_code,404)
            payload['status']='published';payload['title']='Updated admin integration check'
            self.assertEqual(self.client.put(path,json=payload,headers=self.headers).status_code,200)
            public=next(i for i in self.client.get('/api/content/'+kind).json['items'] if i['id']==item_id)
            self.assertEqual(public['title'],payload['title']);self.assertNotIn('answer',public['questions'][0])
            self.assertFalse(self.client.post(submit,json={'answers':[0]}).json['passed'])
            first=self.client.post(submit,json={'answers':[1]}).json
            second=self.client.post(submit,json={'answers':[1]}).json
            self.assertTrue(first['awarded']);self.assertFalse(second['awarded'])
            self.assertEqual(self.client.delete(path,headers=self.headers).status_code,200)
            self.assertNotIn(item_id,[i['id'] for i in self.client.get('/api/content/'+kind).json['items']])
            self.assertEqual(self.client.post(submit,json={'answers':[1]}).status_code,404)
        self.assertTrue(self.client.get('/api/admin/reports').json['attempts'])
        self.assertTrue(self.client.get('/api/admin/audit').json['events'])

    def test_settings_access_and_self_protection(self):
        response=self.client.put('/api/admin/settings',json=dict(name='Temporary test academy',announcement='Hello'),headers=self.headers)
        self.assertEqual(response.status_code,200)
        self.assertEqual(self.client.get('/api/platform/settings').json['name'],'Temporary test academy')
        self.assertEqual(self.client.put('/api/admin/users/'+str(self.uid),json=dict(role='user',disabled=True),headers=self.headers).status_code,400)
        users=self.client.get('/api/admin/users').json['users']
        target=next(u for u in users if u['id']!=self.uid)
        self.assertNotIn('password',target)
        response=self.client.put('/api/admin/users/'+str(target['id']),json=dict(role='user',disabled=True),headers=self.headers)
        self.assertEqual(response.status_code,200)
        with self.client.session_transaction() as session:session['user_id']=target['id']
        self.assertEqual(self.client.get('/api/admin/content').status_code,403)
        self.assertEqual(self.client.post('/api/content/challenges/1/submit',json={'answers':[1]}).status_code,403)

    def test_anonymous_denied_and_invalid_payload(self):
        self.assertEqual(self.app.test_client().get('/api/admin/content').status_code,403)
        self.assertEqual(self.client.post('/api/admin/content',json=[],headers=self.headers).status_code,400)
        invalid=self.payload();invalid['questions'][0]['answer']=99
        self.assertEqual(self.client.post('/api/admin/content',json=invalid,headers=self.headers).status_code,400)


    def test_real_registration_username_email_login_and_learner_records(self):
        import secrets
        suffix=secrets.token_hex(5)
        username='qa_'+suffix
        email=username+'@example.invalid'
        password='QaStrong!72_'+suffix
        class ConnectionProxy:
            def __init__(self,connection):self.connection=connection
            def cursor(self,*args,**kwargs):return self.connection.cursor(*args,**kwargs)
            def commit(self):pass
            def close(self):pass
        with patch('routes.auth.get_connection',return_value=ConnectionProxy(self.connection)):
            response=self.client.post('/api/auth/register',json=dict(username=username,email=email,password=password,role='admin'))
            self.assertEqual(response.status_code,201,response.json)
            uid=response.json['user']['id'];self.assertEqual(response.json['user']['role'],'user')
            for identifier in [username,email]:
                response=self.client.post('/api/auth/login',json=dict(identifier=identifier,password=password))
                self.assertEqual(response.status_code,200,response.json)
                self.assertEqual(response.json['user']['id'],uid)
            self.assertEqual(self.client.post('/api/auth/login',json=dict(identifier=username,password='wrong')).status_code,401)
            csrf=self.client.get('/api/auth/me').json['csrf'];headers={'X-CSRF-Token':csrf}
            self.assertEqual(self.client.get('/api/admin/content').status_code,403)
            initial=self.client.get('/api/learner/summary')
            self.assertEqual(initial.status_code,200,initial.json)
            self.assertEqual(initial.json['completed'],0)
            self.assertEqual(initial.json['points'],0)
            self.assertEqual(self.client.post('/api/learner/certificate',json={},headers=headers).status_code,409)
            content=self.client.get('/api/content/challenges').json['items'][0]
            from services import admin_repository as repository
            with repository.database() as cursor:
                items=[i for i in repository.all_content(cursor) if i['status']=='published']
            for item in items:
                response=self.client.post('/api/content/'+item['kind']+'/'+str(item['id'])+'/submit',json={'answers':[q['answer'] for q in item['questions']]})
                self.assertEqual(response.status_code,200,response.json)
                self.assertTrue(response.json['passed'])
            summary=self.client.get('/api/learner/summary').json
            self.assertEqual(summary['overall_progress'],100)
            self.assertTrue(summary['certificate_eligible'])
            self.assertEqual(self.client.get('/api/progress').json['overall_progress'],100)
            self.assertEqual(self.client.get('/api/progress?user_id='+str(self.uid)).status_code,403)
            self.assertEqual(self.client.get('/api/lab/attempts').status_code,200)
            report=self.client.post('/api/learner/reports',json={'title':'QA report'},headers=headers)
            self.assertEqual(report.status_code,200,report.json)
            self.assertEqual(self.client.get('/api/learner/reports/'+str(report.json['id'])).json['report']['user']['id'],uid)
            cert=self.client.post('/api/learner/certificate',json={},headers=headers)
            self.assertEqual(cert.status_code,200,cert.json)
            number=cert.json['certificates'][0]['certificate_number']
            self.assertTrue(self.client.get('/api/certificates/verify/'+number).json['valid'])
            self.assertEqual(self.client.post('/api/learner/certificate',json={},headers=headers).json['certificates'][0]['certificate_number'],number)
            self.assertEqual(self.client.get('/api/learner/leaderboard').status_code,200)
            self.assertEqual(self.client.post('/api/auth/logout',headers=headers).status_code,200)
            self.assertEqual(self.client.get('/api/learner/summary').status_code,401)

if __name__=='__main__':unittest.main()

