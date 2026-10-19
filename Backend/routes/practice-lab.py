from flask import Blueprint,jsonify,request
from routes.admin import public_content,public_item,submit
from routes.learner import learner
from services import admin_repository as repo
lab_bp=Blueprint('lab',__name__)

@lab_bp.get('/api/lab/topics')
def topics():
    with repo.database() as cursor:
        return jsonify(success=True,topics=[public_item(i) for i in repo.all_content(cursor,'labs') if i['status']=='published'])

@lab_bp.get('/api/lab/topics/<int:topic_id>')
def topic(topic_id):
    with repo.database() as cursor:item=repo.get_content(cursor,'labs',topic_id)
    if not item or item['deleted'] or item['status']!='published':return jsonify(error='Topic not found.'),404
    return jsonify(success=True,topic=public_item(item))

@lab_bp.post('/api/lab/attempt')
@lab_bp.post('/api/lab/progress')
@learner
def attempt(user):
    data=request.get_json(silent=True)
    if not isinstance(data,dict) or type(data.get('topic_id')) is not int:return jsonify(error='A topic ID and answer list are required.'),400
    if data.get('user_id',user['id'])!=user['id']:return jsonify(error='You can only submit your own work.'),403
    return submit('labs',data['topic_id'])

@lab_bp.get('/api/lab/attempts')
@learner
def attempts(user):
    requested=request.args.get('user_id',type=int)
    if requested and requested!=user['id']:return jsonify(error='You can only view your own attempts.'),403
    with repo.database() as cursor:
        result=repo.rows(cursor,'SELECT a.id,a.lab_topic_id AS topic_id,t.title AS topic_title,a.score,a.status,a.completed_at FROM lab_attempts a JOIN lab_topics t ON t.id=a.lab_topic_id WHERE a.user_id=%s ORDER BY a.id DESC',(user['id'],))
        return jsonify(success=True,attempts=result)
