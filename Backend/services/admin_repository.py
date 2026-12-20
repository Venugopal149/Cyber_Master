"""MySQL storage for the admin editor; uses the project's existing tables."""
import json
from contextlib import contextmanager
from pathlib import Path
from database import get_connection

TABLES = {'lessons':'lessons', 'simulations':'simulations', 'challenges':'challenges', 'quizzes':'quizzes', 'labs':'lab_topics'}

@contextmanager
def database():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        yield cursor
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()


def rows(cursor, sql, params=()):
    cursor.execute(sql, params)
    return cursor.fetchall()


def metadata(cursor, kind, item_id):
    result = rows(cursor, 'SELECT content FROM content_overrides WHERE kind=%s AND item_id=%s', (kind,item_id))
    if not result:
        return {}
    try:
        value = json.loads(result[0]['content'])
        return value if isinstance(value, dict) else {'body': result[0]['content']}
    except (ValueError, TypeError):
        return {'body': result[0]['content']}


def normalize(cursor, kind, row):
    meta = metadata(cursor, kind, row['id'])
    questions = meta.get('questions', [])
    if kind == 'quizzes':
        questions = [dict(prompt=q['question'], choices=[q['option_'+key] for key in 'abcd' if q['option_'+key]],
                          answer=ord(q['correct_answer'].lower())-97, explanation=q['explanation'] or '')
                     for q in rows(cursor, 'SELECT * FROM quiz_questions WHERE quiz_id=%s ORDER BY id', (row['id'],))]
    body = row.get('content') if kind in ('lessons','labs') else row.get('scenario', row.get('description'))
    return dict(id=row['id'], kind=kind, title=row['title'], body=meta.get('body',body or ''),
                status=meta.get('status','published' if row['is_active'] else 'archived'),
                points=int(row.get('points',meta.get('points',10)) or 0), position=int(row.get('order_number',meta.get('position',row['id']))),
                questions=questions, range=meta.get('range'), description=row.get('short_description',row.get('description','')) or '',
                difficulty=row.get('difficulty','Beginner'), category=row.get('category','') or '',
                threat_level=row.get('threat_level','Medium'), objectives=row.get('objectives','') or '',
                instructions=row.get('instructions','') or '', hints=row.get('hints',3), deleted=meta.get('deleted',False))


def all_content(cursor, kind=None):
    result=[]
    for key in ([kind] if kind else TABLES):
        for row in rows(cursor, 'SELECT * FROM '+TABLES[key]+' ORDER BY id'):
            item=normalize(cursor,key,row)
            if not item['deleted']:
                result.append(item)
    return sorted(result,key=lambda i:(i['kind'],i['position'],i['id']))


def get_content(cursor, kind, item_id):
    result=rows(cursor,'SELECT * FROM '+TABLES[kind]+' WHERE id=%s',(item_id,))
    return normalize(cursor,kind,result[0]) if result else None


def audit(cursor, actor, action, target):
    cursor.execute('INSERT INTO audit_events(actor_id,action,target,details) VALUES(%s,%s,%s,%s)',
                   (actor,action,target,'Changed through the admin dashboard'))


def save(cursor, item, item_id=None):
    kind=item['kind']; active=int(item['status']=='published')
    description=item.get('description','')
    values={'title':item['title'],'is_active':active}
    if kind=='lessons':
        values.update(short_description=description,content=item['body'],order_number=item['position'])
    else:
        values['description']=description
    if kind in ('simulations','challenges','labs'):
        values['difficulty']=item.get('difficulty','Beginner')
    if kind in ('simulations','challenges'):
        values.update(scenario=item['body'],points=item['points'])
    if kind=='simulations':
        values.update(threat_level=item.get('threat_level','Medium'),objectives=item.get('objectives',''))
    if kind=='challenges':
        values.update(category=item.get('category',''),hints=item.get('hints',3))
    if kind=='labs':
        values.update(content=item['body'],instructions=item.get('instructions',''),category=item.get('category',''),order_number=item['position'])
    if kind=='quizzes':
        values['total_questions']=len(item['questions'])
    if item_id is None:
        cursor.execute('INSERT INTO '+TABLES[kind]+' ('+','.join(values)+') VALUES ('+','.join(['%s']*len(values))+')',tuple(values.values()))
        item_id=cursor.lastrowid
    else:
        cursor.execute('UPDATE '+TABLES[kind]+' SET '+','.join(k+'=%s' for k in values)+' WHERE id=%s',(*values.values(),item_id))
    # Keep flexible editor metadata in the existing override table, not another database.
    extra={key:item[key] for key in ('body','status','points','position','questions')}
    if item.get('range'): extra['range']=item['range']
    cursor.execute('INSERT INTO content_overrides(kind,item_id,content) VALUES(%s,%s,%s) ON DUPLICATE KEY UPDATE content=VALUES(content)',
                   (kind,item_id,json.dumps(extra)))
    if kind=='quizzes':
        cursor.execute('DELETE FROM quiz_questions WHERE quiz_id=%s',(item_id,))
        for q in item['questions']:
            options=q['choices']+['']*(4-len(q['choices']))
            cursor.execute('INSERT INTO quiz_questions(quiz_id,question,option_a,option_b,option_c,option_d,correct_answer,explanation) VALUES(%s,%s,%s,%s,%s,%s,%s,%s)',
                           (item_id,q['prompt'],*options,chr(97+q['answer']),q.get('explanation','')))
    return item_id


def remove(cursor,kind,item_id):
    # Preserve foreign keys, historical attempts, and reports.
    meta=metadata(cursor,kind,item_id);meta.update(status='archived',deleted=True)
    cursor.execute('UPDATE '+TABLES[kind]+' SET is_active=0 WHERE id=%s',(item_id,))
    cursor.execute('INSERT INTO content_overrides(kind,item_id,content) VALUES(%s,%s,%s) ON DUPLICATE KEY UPDATE content=VALUES(content)',(kind,item_id,json.dumps(meta)))


def settings(cursor):
    data={r['name']:r['value'] for r in rows(cursor,'SELECT name,value FROM platform_settings WHERE name IN (%s,%s)',('name','announcement'))}
    return dict(name=data.get('name','Cyber Master'),announcement=data.get('announcement',''))


def record_completion(cursor,uid,item):
    # Serialize completions per account so concurrent submissions cannot award twice.
    cursor.execute('SELECT id FROM users WHERE id=%s FOR UPDATE',(uid,));cursor.fetchone()
    kind=item['kind'];item_id=item['id']
    specs={'simulations':('simulation_attempts','simulation_id'), 'challenges':('challenge_attempts','challenge_id'),
           'quizzes':('quiz_attempts','quiz_id'), 'labs':('lab_attempts','lab_topic_id')}
    module={'labs':'practice_lab','quizzes':'main_quiz'}.get(kind,kind)
    existing=rows(cursor,'SELECT id FROM progress WHERE user_id=%s AND module_name=%s AND module_id=%s AND status=%s',(uid,module,item_id,'completed'))
    if existing:
        return False
    if kind in specs:
        table,column=specs[kind]
        if kind=='quizzes':
            cursor.execute('INSERT INTO quiz_attempts(user_id,quiz_id,score,total_questions,percentage) VALUES(%s,%s,%s,%s,100)',(uid,item_id,item['points'],len(item['questions'])))
        else:
            cursor.execute('INSERT INTO '+table+'(user_id,'+column+',score,status,completed_at) VALUES(%s,%s,%s,%s,NOW())',(uid,item_id,item['points'],'completed'))
    cursor.execute('INSERT INTO progress(user_id,module_name,module_id,progress_percentage,status) VALUES(%s,%s,%s,100,%s) ON DUPLICATE KEY UPDATE progress_percentage=100,status=VALUES(status),last_activity=NOW()',(uid,module,item_id,'completed'))
    return True


def reports(cursor):
    result=[]
    for kind,table,column in [('simulations','simulation_attempts','simulation_id'),('challenges','challenge_attempts','challenge_id'),('quizzes','quiz_attempts','quiz_id'),('labs','lab_attempts','lab_topic_id')]:
        condition='' if kind=='quizzes' else " WHERE a.status='completed'"
        result.extend(dict(r,kind=kind) for r in rows(cursor,'SELECT a.user_id,u.username,c.title,a.score,a.completed_at FROM '+table+' a JOIN users u ON u.id=a.user_id LEFT JOIN '+TABLES[kind]+' c ON c.id=a.'+column+condition+' ORDER BY a.completed_at DESC LIMIT 500'))
    result.extend(dict(r,kind='lessons') for r in rows(cursor,"SELECT p.user_id,u.username,l.title,0 AS score,p.last_activity AS completed_at FROM progress p JOIN users u ON u.id=p.user_id LEFT JOIN lessons l ON l.id=p.module_id WHERE p.module_name='lessons' AND p.status='completed' ORDER BY p.last_activity DESC LIMIT 500"))
    return sorted(result,key=lambda r:str(r['completed_at'] or ''),reverse=True)[:500]


def seed_missing():
    """Explicit initialization: preserve populated categories, import only empty ones."""
    seed=json.loads((Path(__file__).resolve().parents[1]/'content_seed.json').read_text(encoding='utf-8'))
    added=0
    with database() as cursor:
        for kind in TABLES:
            if rows(cursor,'SELECT id FROM '+TABLES[kind]+' LIMIT 1'):
                continue
            for item in seed:
                if item['kind']==kind:
                    save(cursor,item);added+=1
    return added


def seed_missing_simulations():
    """Add absent catalog scenarios without replacing edits or deleted entries."""
    seed=json.loads((Path(__file__).resolve().parents[1]/'content_seed.json').read_text(encoding='utf-8'))
    added=0
    with database() as cursor:
        existing={row['title'].strip().casefold() for row in rows(cursor,'SELECT title FROM simulations')}
        for item in seed:
            if item['kind']=='simulations' and item['title'].strip().casefold() not in existing:
                save(cursor,item)
                existing.add(item['title'].strip().casefold())
                added+=1
    return added
