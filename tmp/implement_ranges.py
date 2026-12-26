from pathlib import Path
p=Path('Backend/services/admin_repository.py')
s=p.read_text();s=s.replace('questions=questions, description=',"questions=questions, range=meta.get('range'), description=")
s=s.replace("extra={key:item[key] for key in ('body','status','points','position','questions')}","extra={key:item[key] for key in ('body','status','points','position','questions')}\n    if item.get('range'): extra['range']=item['range']")
p.write_text(s)
p=Path('Backend/routes/admin.py');s=p.read_text();s=s.replace("item.pop('deleted',None)","if item.get('range'):\n        item['range']=dict(item['range'])\n        item['range']['tasks']=[dict(id=t['id'],label=t['label'],**({'command':t['command']} if item['range'].get('guided') else {})) for t in item['range']['tasks']]\n        item['range'].pop('report',None)\n    item.pop('deleted',None)")
a=s.index("        answers=data.get('answers',[])");b=s.index("        awarded=",a)
s=s[:a]+'''        if item.get('range'):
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
'''+s[b:]
# A stateless simulated terminal validates ordered actions without running real commands.
s+='''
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
        output='Commands: files, read <file>, identify <indicator>, asset <name>, preserve <file>, verify. Response verbs: block, quarantine, revoke, isolate, isolate-group, disable, restrict-route, private, rotate, remove, remove-role, restore, patch, deploy, revoke-role, rebuild. Use evidence values as arguments. All actions are fictional.'
    elif lowered=='files': output='\\n'.join(f['name'] for f in spec['files'])
    elif stage<len(tasks) and lowered==tasks[stage]['command'].casefold():
        output=tasks[stage]['output']; stage+=1; accepted=True
    elif lowered.startswith('read '):
        found=next((f for f in spec['files'] if f['name'].casefold()==lowered[5:]),None)
        output=found['content'] if found else 'No such evidence file. Run files.'
    else: output='Action rejected: review the evidence and complete the current objective first. No state changed.'
    return jsonify(output=output,accepted=accepted,completed=stage,total=len(tasks),ready=stage==len(tasks))
'''
p.write_text(s)
