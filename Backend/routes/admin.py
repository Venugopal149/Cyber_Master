"""Admin APIs backed by the existing cyber_master MySQL tables."""
import secrets
from functools import wraps
from flask import Blueprint, jsonify, request, session
from mysql.connector import Error as DatabaseError
from services import admin_repository as repo

admin_bp=Blueprint('admin',__name__)
KINDS=tuple(repo.TABLES)


def current_user():
    uid=session.get('user_id')
    if not uid:return None
    with repo.database() as cursor:
        records=repo.rows(cursor,'SELECT u.id,u.username,u.email,u.role FROM users u LEFT JOIN user_access a ON a.user_id=u.id WHERE u.id=%s AND COALESCE(a.enabled,1)=1',(uid,))
        return records[0] if records else None


def account_enabled(uid):
    with repo.database() as cursor:
        result=repo.rows(cursor,'SELECT enabled FROM user_access WHERE user_id=%s',(uid,))
        return not result or bool(result[0]['enabled'])


@admin_bp.errorhandler(DatabaseError)
def database_error(error):
    return jsonify(error='Database unavailable. Check the MySQL connection and table setup.'),503


def administrator(fn):
    @wraps(fn)
    def wrapped(*args,**kwargs):
        user=current_user()
        if not user or user['role']!='admin':
            return jsonify(error='Administrator login required.'),403
        if request.method!='GET' and not secrets.compare_digest(request.headers.get('X-CSRF-Token',''),session.get('csrf') or secrets.token_hex(32)):
            return jsonify(error='Session verification failed. Reload this page.'),403
        return fn(*args,**kwargs)
    return wrapped


@admin_bp.get('/api/admin/me')
@administrator
def me():
    session.setdefault('csrf',secrets.token_hex(32))
    return jsonify(user=current_user(),csrf=session['csrf'])


@admin_bp.get('/api/auth/me')
def account():
    user=current_user()
    if user:session.setdefault('csrf',secrets.token_hex(32))
    return jsonify(user=user,csrf=session.get('csrf') if user else None)


@admin_bp.post('/api/auth/logout')
def logout():
    if session.get('user_id') and not secrets.compare_digest(request.headers.get('X-CSRF-Token',''),session.get('csrf') or secrets.token_hex(32)):
        return jsonify(error='Session verification failed. Reload this page.'),403
    session.clear()
    return jsonify(success=True)


@admin_bp.get('/api/admin/content')
@administrator
def contents():
    with repo.database() as cursor:
        return jsonify(items=repo.all_content(cursor))


def validate(data):
    if not isinstance(data,dict) or data.get('kind') not in KINDS:
        raise ValueError('Choose a valid content section.')
    if not isinstance(data.get('title'),str) or not 1<=len(data['title'].strip())<=200:
        raise ValueError('A title of 1–200 characters is required.')
    if data.get('status') not in ('draft','published','archived'):
        raise ValueError('Choose draft, published, or archived.')
    if not isinstance(data.get('body',''),str) or len(data.get('body',''))>60000:
        raise ValueError('Content must be text, up to 60,000 characters.')
    for key in ('points','position'):
        if type(data.get(key)) is not int or not 0<=data[key]<=10000:
            raise ValueError(f'{key} must be between 0 and 10000.')
    questions=data.get('questions',[])
    if not isinstance(questions,list) or len(questions)>100:
        raise ValueError('Use at most 100 questions.')
    for q in questions:
        if not isinstance(q,dict) or not isinstance(q.get('prompt'),str) or not q['prompt'].strip() or len(q['prompt'])>2000:
            raise ValueError('Every question needs a prompt of at most 2000 characters.')
        choices=q.get('choices')
        if not isinstance(choices,list) or not 2<=len(choices)<=4 or not all(isinstance(c,str) and c.strip() and len(c)<=500 for c in choices):
            raise ValueError('Each question needs 2–4 answer choices, up to 500 characters each.')
        if type(q.get('answer')) is not int or not 0<=q['answer']<len(choices):
            raise ValueError('Select a correct answer for every question.')
        if not isinstance(q.get('explanation',''),str) or len(q.get('explanation',''))>3000:
            raise ValueError('Explanation must be text, up to 3000 characters.')
    range_value=None
    if data.get('range') is not None:
        from services.range_validation import validate_range
        range_value=validate_range(data['range'],data['kind'])
    if data['kind']!='lessons' and data['status']=='published' and not questions and not range_value:
        raise ValueError('Published activities need at least one question.')
    result={key:data[key] for key in ('kind','title','status','points','position')}
    result.update(title=data['title'].strip(),body=data.get('body',''),questions=questions)
    if range_value:
        result['range']=range_value
        result['questions']=[]
    for key,limit in [('description',5000),('category',100),('objectives',5000),('instructions',5000)]:
        value=data.get(key,'')
        if not isinstance(value,str) or len(value)>limit:raise ValueError(f'{key} must be text, up to {limit} characters.')
        result[key]=value
    result['difficulty']=data.get('difficulty','Beginner')
    if result['difficulty'] not in ('Beginner','Intermediate','Advanced'):raise ValueError('Choose a valid difficulty.')
    result['threat_level']=data.get('threat_level','Medium')
    if result['threat_level'] not in ('Low','Medium','High','Critical'):raise ValueError('Choose a valid threat level.')
    result['hints']=data.get('hints',3)
    if type(result['hints']) is not int or not 0<=result['hints']<=20:raise ValueError('Hints must be between 0 and 20.')
    import json
    if len(json.dumps(result).encode('utf-8'))>64000:raise ValueError('This item is too large. Shorten the content or split it into activities.')
    return result


@admin_bp.post('/api/admin/content')
@admin_bp.route('/api/admin/content/<kind>/<int:item_id>',methods=['PUT','DELETE'])
@administrator
def save_content(kind=None,item_id=None):
    if kind is not None and kind not in KINDS:return jsonify(error='Unknown section.'),404
    with repo.database() as cursor:
        if item_id is not None:
            existing=repo.get_content(cursor,kind,item_id)
            if not existing or existing['deleted']:return jsonify(error='Content not found.'),404
        if request.method=='DELETE':
            repo.remove(cursor,kind,item_id)
            repo.audit(cursor,session['user_id'],'content.remove',f'{kind}/{item_id}')
            return jsonify(success=True)
        try:
            payload=request.get_json(silent=True)
            if item_id is not None and isinstance(payload,dict) and 'range' not in payload and existing.get('range'):
                payload['range']=existing['range']
            item=validate(payload)
            if kind and item['kind']!=kind:raise ValueError('Content cannot move between sections.')
        except ValueError as error:return jsonify(error=str(error)),400
        item_id=repo.save(cursor,item,item_id)
        repo.audit(cursor,session['user_id'],'content.save',f'{item["kind"]}/{item_id}')
    return jsonify(success=True,id=item_id,kind=item['kind'])


def public_item(item):
    item=dict(item)
    item['questions']=[dict(prompt=q['prompt'],choices=q['choices']) for q in item['questions']]
    if item.get('range'):
        item['range']=dict(item['range'])
        item['range']['tasks']=[dict(id=t['id'],label=t['label'],**({'command':t['command']} if item['range'].get('guided') else {})) for t in item['range']['tasks']]
        item['range'].pop('report',None)
    item.pop('deleted',None)
    return item


@admin_bp.get('/api/content/<kind>')
def public_content(kind):
    if kind not in KINDS:return jsonify(error='Unknown section.'),404
    with repo.database() as cursor:
        return jsonify(items=[public_item(item) for item in repo.all_content(cursor,kind) if item['status']=='published'])


@admin_bp.post('/api/content/<kind>/<int:item_id>/submit')
def submit(kind,item_id):
    if kind not in KINDS:return jsonify(error='Unknown section.'),404
    user=current_user()
    if session.get('user_id') and not user:return jsonify(error='Please sign in with an active account.'),403
    data=request.get_json(silent=True)
    if not isinstance(data,dict):return jsonify(error='Send an answer list.'),400
    with repo.database() as cursor:
        item=repo.get_content(cursor,kind,item_id)
        if not item or item['deleted'] or item['status']!='published':return jsonify(error='Activity unavailable.'),404
        if item.get('range'):
            spec=item['range']; commands=data.get('commands',[])
            expected=[t['command'].casefold() for t in spec['tasks']]
            if not isinstance(commands,list) or len(commands)>100 or any(not isinstance(c,str) or len(c)>500 for c in commands):
                return jsonify(error='Send a valid command transcript.'),400
            completed=0
            for command in commands:
                if completed<len(expected) and command.strip().casefold()==expected[completed]: completed+=1
            report=data.get('report',{})
            valid_report=isinstance(report,dict) and all(isinstance(report.get(k),str) and report[k].strip().casefold()==v.casefold() for k,v in spec['report'].items())
            passed=completed==len(expected) and valid_report
            results=[dict(correct=passed,explanation=spec['debrief'] if passed else 'Finish the investigation in order and submit the affected asset and decisive indicator.')]
        else:
            answers=data.get('answers',[])
            if not isinstance(answers,list) or len(answers)!=len(item['questions']) or any(type(a) is not int or not 0<=a<len(q['choices']) for a,q in zip(answers,item['questions'])):
                return jsonify(error='Answer every question using a valid choice.'),400
            results=[dict(correct=a==q['answer'],explanation=q.get('explanation','')) for a,q in zip(answers,item['questions'])]
            passed=all(r['correct'] for r in results)
        awarded=repo.record_completion(cursor,user['id'],item) if passed and user else False
    return jsonify(passed=passed,score=item['points'] if passed else 0,awarded=awarded,saved=bool(user),results=results)


@admin_bp.route('/api/admin/settings',methods=['GET','PUT'])
@administrator
def settings():
    with repo.database() as cursor:
        if request.method=='PUT':
            data=request.get_json(silent=True)
            if not isinstance(data,dict) or not all(isinstance(data.get(k),str) and len(data[k])<=1000 for k in ('name','announcement')) or not data['name'].strip():
                return jsonify(error='Enter a name and announcement, up to 1000 characters.'),400
            for key in ('name','announcement'):
                cursor.execute('INSERT INTO platform_settings(name,value) VALUES(%s,%s) ON DUPLICATE KEY UPDATE value=VALUES(value)',(key,data[key]))
            repo.audit(cursor,session['user_id'],'settings.save','platform')
        return jsonify(repo.settings(cursor))


@admin_bp.get('/api/platform/settings')
def public_settings():
    with repo.database() as cursor:return jsonify(repo.settings(cursor))


@admin_bp.get('/api/admin/users')
@admin_bp.put('/api/admin/users/<int:uid>')
@administrator
def users(uid=None):
    with repo.database() as cursor:
        if uid is None:
            result=repo.rows(cursor,'SELECT u.id,u.username,u.email,u.role,COALESCE(a.enabled,1) AS enabled FROM users u LEFT JOIN user_access a ON a.user_id=u.id ORDER BY u.id')
            return jsonify(users=[dict(u,disabled=not u.pop('enabled')) for u in result])
        data=request.get_json(silent=True)
        if not isinstance(data,dict) or data.get('role') not in ('admin','user') or type(data.get('disabled')) is not bool:
            return jsonify(error='Choose a valid role and account status.'),400
        if uid==session['user_id']:return jsonify(error='You cannot change your own role or disable your own account.'),400
        if not repo.rows(cursor,'SELECT id FROM users WHERE id=%s',(uid,)):return jsonify(error='User not found.'),404
        cursor.execute('UPDATE users SET role=%s WHERE id=%s',(data['role'],uid))
        cursor.execute('INSERT INTO user_access(user_id,enabled) VALUES(%s,%s) ON DUPLICATE KEY UPDATE enabled=VALUES(enabled),updated_at=NOW()',(uid,int(not data['disabled'])))
        repo.audit(cursor,session['user_id'],'user.access',str(uid))
    return jsonify(success=True)


@admin_bp.get('/api/admin/reports')
@administrator
def reports():
    with repo.database() as cursor:return jsonify(attempts=repo.reports(cursor))


@admin_bp.get('/api/admin/audit')
@administrator
def audit():
    with repo.database() as cursor:
        return jsonify(events=repo.rows(cursor,'SELECT a.id,a.action,a.target,a.created_at,u.username FROM audit_events a LEFT JOIN users u ON u.id=a.actor_id ORDER BY a.id DESC LIMIT 200'))

@admin_bp.post('/api/content/<kind>/<int:item_id>/command')
def range_command(kind,item_id):
    if kind not in ('simulations','challenges'): return jsonify(error='Unknown range.'),404
    data=request.get_json(silent=True)
    if not isinstance(data,dict): return jsonify(error='Send a command.'),400
    command=data.get('command',''); transcript=data.get('commands',[])
    if not isinstance(command,str) or len(command)>500 or not isinstance(transcript,list) or len(transcript)>100 or any(not isinstance(c,str) or len(c)>500 for c in transcript):
        return jsonify(error='Invalid command transcript.'),400
    with repo.database() as cursor:
        item=repo.get_content(cursor,kind,item_id)
    if not item or item['deleted'] or item['status']!='published' or not item.get('range'): return jsonify(error='Range unavailable.'),404
    spec=item['range']; tasks=spec['tasks']; stage=0
    for c in transcript:
        if stage<len(tasks) and c.strip().casefold()==tasks[stage]['command'].casefold(): stage+=1
    command=command.strip(); lowered=command.casefold()
    accepted=False
    if lowered=='help':
        output='Commands: files, read <file>, identify <indicator>, asset <name>, preserve <file>, verify. Response syntax: block <source-or-domain>; quarantine <message-id>; revoke <session-or-account>; isolate <host>; isolate-group <host1,host2>; disable <host> <service>; restrict-route <path>; private <bucket>; rotate <account>; remove <persistence-entry>; remove-role <account> <role>; restore <share> <backup>; patch <host> <patch-id>; deploy <build>; revoke-role <account> <role>; rebuild <host> <image>. Use evidence values as arguments. All actions are fictional.'
    elif lowered=='files': output='\n'.join(f['name'] for f in spec['files'])
    elif stage<len(tasks) and lowered==tasks[stage]['command'].casefold():
        output=tasks[stage]['output']; stage+=1; accepted=True
    elif lowered.startswith('read '):
        found=next((f for f in spec['files'] if f['name'].casefold()==lowered[5:]),None)
        output=found['content'] if found else 'No such evidence file. Run files.'
    else: output='Action rejected: review the evidence and complete the current objective first. No state changed.'
    return jsonify(output=output,accepted=accepted,completed=stage,total=len(tasks),ready=stage==len(tasks))
