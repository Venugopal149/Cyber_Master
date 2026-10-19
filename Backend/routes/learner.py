"""Learner dashboards, reports and earned certificates from MySQL activity data."""
import json
import secrets
from functools import wraps
from flask import Blueprint, jsonify, request, session
from mysql.connector import Error as DatabaseError
from routes.admin import current_user
from services import admin_repository as repo

learner_bp=Blueprint('learner',__name__)
MODULES={'lessons':'lessons','simulations':'simulations','challenges':'challenges','quizzes':'main_quiz','labs':'practice_lab'}

@learner_bp.errorhandler(DatabaseError)
def unavailable(error):return jsonify(error='Learning database unavailable.'),503

def learner(fn):
    @wraps(fn)
    def wrapped(*args,**kwargs):
        user=current_user()
        if not user:return jsonify(error='Please sign in to view your learning records.'),401
        if request.method!='GET' and not secrets.compare_digest(request.headers.get('X-CSRF-Token',''),session.get('csrf') or secrets.token_hex(32)):
            return jsonify(error='Session verification failed. Reload this page.'),403
        return fn(user,*args,**kwargs)
    return wrapped

def snapshot(cursor,user):
    items=[item for item in repo.all_content(cursor) if item['status']=='published']
    progress=repo.rows(cursor,'SELECT module_name,module_id,MAX(progress_percentage) AS progress,MAX(last_activity) AS last_activity FROM progress WHERE user_id=%s GROUP BY module_name,module_id',(user['id'],))
    progress_map={(r['module_name'].lower().replace(' ','_'),r['module_id']):float(r['progress']) for r in progress}
    modules={};activities=[];points=0
    for kind,module in MODULES.items():
        selected=[i for i in items if i['kind']==kind]
        complete=[i for i in selected if progress_map.get((module,i['id']),0)>=100]
        partial=sum(min(100,progress_map.get((module,i['id']),0)) for i in selected)
        modules[kind]=dict(total=len(selected),completed=len(complete),percentage=round(partial/len(selected)) if selected else 0,points=sum(i['points'] for i in complete))
        points+=sum(i['points'] for i in complete)
        for item in selected:
            value=progress_map.get((module,item['id']),0)
            if value:activities.append(dict(kind=kind,title=item['title'],progress=value,id=item['id']))
    completed=sum(m['completed'] for m in modules.values());total=len(items)
    badges=[dict(id='first-lesson',name='First Lesson',earned=modules['lessons']['completed']>=1),
            dict(id='scholar',name='Lesson Scholar',earned=modules['lessons']['total']>0 and modules['lessons']['completed']==modules['lessons']['total']),
            dict(id='challenger',name='Challenge Solver',earned=modules['challenges']['completed']>=1),
            dict(id='investigator',name='Simulation Investigator',earned=modules['simulations']['completed']>=1),
            dict(id='quiz-pass',name='Quiz Complete',earned=modules['quizzes']['completed']>=1),
            dict(id='lab-practice',name='Practice Explorer',earned=modules['labs']['completed']>=1)]
    certificates=repo.rows(cursor,'SELECT certificate_number,title,issue_date,score FROM certificates WHERE user_id=%s ORDER BY id DESC',(user['id'],))
    return dict(user=user,modules=modules,points=points,completed=completed,total=total,overall_progress=round(100*completed/total) if total else 0,
                security_score=round(100*completed/total) if total else 0,badges=badges,activities=activities,certificates=certificates,
                certificate_eligible=bool(total and completed==total))

@learner_bp.get('/api/learner/summary')
@learner
def summary(user):
    with repo.database() as cursor:return jsonify(snapshot(cursor,user))

@learner_bp.get('/api/learner/leaderboard')
@learner
def leaderboard(user):
    with repo.database() as cursor:
        users=repo.rows(cursor,"SELECT u.id,u.username,u.role FROM users u LEFT JOIN user_access a ON a.user_id=u.id WHERE u.role='user' AND COALESCE(a.enabled,1)=1")
        players=[]
        for account in users:
            data=snapshot(cursor,account)
            players.append(dict(id=account['id'],username=account['username'],points=data['points'],completed=data['completed']))
        players.sort(key=lambda p:(-p['points'],-p['completed'],p['username'].lower()))
        return jsonify(players=[dict(p,rank=i+1) for i,p in enumerate(players)])

@learner_bp.route('/api/learner/reports',methods=['GET','POST'])
@learner
def reports(user):
    with repo.database() as cursor:
        if request.method=='POST':
            data=request.get_json(silent=True)
            if not isinstance(data,dict) or not isinstance(data.get('title'),str) or not 1<=len(data['title'].strip())<=200:
                return jsonify(error='Enter a report title of 1–200 characters.'),400
            report=snapshot(cursor,user)
            cursor.execute('INSERT INTO reports(user_id,report_type,title,report_data) VALUES(%s,%s,%s,%s)',(user['id'],'learning',data['title'].strip(),json.dumps(report,default=str)))
            return jsonify(id=cursor.lastrowid,report=report)
        return jsonify(reports=repo.rows(cursor,'SELECT id,title,generated_at FROM reports WHERE user_id=%s ORDER BY id DESC LIMIT 100',(user['id'],)))

@learner_bp.get('/api/learner/reports/<int:report_id>')
@learner
def report(user,report_id):
    with repo.database() as cursor:
        result=repo.rows(cursor,'SELECT report_data FROM reports WHERE id=%s AND user_id=%s',(report_id,user['id']))
        if not result:return jsonify(error='Report not found.'),404
        return jsonify(report=json.loads(result[0]['report_data']))

@learner_bp.route('/api/learner/certificate',methods=['GET','POST'])
@learner
def certificate(user):
    with repo.database() as cursor:
        data=snapshot(cursor,user)
        if request.method=='POST':
            if not data['certificate_eligible']:return jsonify(error='Complete all published learning activities before requesting a certificate.'),409
            cursor.execute('SELECT id FROM users WHERE id=%s FOR UPDATE',(user['id'],));cursor.fetchone()
            existing=repo.rows(cursor,'SELECT id FROM certificates WHERE user_id=%s LIMIT 1',(user['id'],))
            if not existing:
                code='CM-'+secrets.token_hex(10).upper()
                cursor.execute('INSERT INTO certificates(user_id,certificate_number,title,issue_date,score) VALUES(%s,%s,%s,CURDATE(),%s)',(user['id'],code,'Cyber Master Course Completion',data['security_score']))
                cursor.execute('INSERT INTO certificate_verifications(certificate_id,verification_code) VALUES(%s,%s)',(cursor.lastrowid,code))
            data=snapshot(cursor,user)
        return jsonify(eligible=data['certificate_eligible'],certificates=data['certificates'],completed=data['completed'],total=data['total'])

@learner_bp.get('/api/certificates/verify/<code>')
def verify(code):
    if len(code)>100:return jsonify(valid=False),404
    with repo.database() as cursor:
        result=repo.rows(cursor,'SELECT c.certificate_number,c.title,c.issue_date,u.username FROM certificates c JOIN certificate_verifications v ON v.certificate_id=c.id JOIN users u ON u.id=c.user_id WHERE v.verification_code=%s',(code,))
        return (jsonify(valid=True,certificate=result[0]),200) if result else (jsonify(valid=False),404)
