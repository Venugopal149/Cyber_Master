from flask import Blueprint, jsonify, request
from routes.learner import learner, snapshot, MODULES
from routes.admin import submit
from services import admin_repository as repo
progress_bp=Blueprint('progress',__name__)

@progress_bp.get('/api/progress')
@learner
def get_progress(user):
    requested=request.args.get('user_id',type=int)
    if requested and requested!=user['id']:return jsonify(error='You can only view your own progress.'),403
    with repo.database() as cursor:data=snapshot(cursor,user)
    modules={MODULES[k]:m['percentage'] for k,m in data['modules'].items()}
    return jsonify(success=True,overall_progress=data['overall_progress'],completed_modules=sum(m['percentage']==100 for m in data['modules'].values()),
                   active_modules=sum(0<m['percentage']<100 for m in data['modules'].values()),security_score=data['security_score'],modules=modules,
                   activities=[dict(module=a['title'],progress=a['progress'],status='completed' if a['progress']>=100 else 'in progress') for a in data['activities']])

@progress_bp.post('/api/progress/update')
@learner
def update_progress(user):
    data=request.get_json(silent=True)
    if not isinstance(data,dict):return jsonify(error='Invalid progress request.'),400
    if data.get('user_id',user['id'])!=user['id']:return jsonify(error='You can only update your own progress.'),403
    # Completion is awarded by the same server-side answer checker used by learning pages.
    kind=next((k for k,v in MODULES.items() if v==data.get('module_name')),None)
    item_id=data.get('module_id')
    if not kind or type(item_id) is not int:return jsonify(error='Choose a valid module and activity.'),400
    return submit(kind,item_id)
