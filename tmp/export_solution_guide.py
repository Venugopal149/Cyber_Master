from pathlib import Path
from services.admin_repository import database,all_content
from app import create_app
out=Path(r'C:\Users\SHANKAR A\Documents\Codex\2026-11-10\hi-2\outputs');out.mkdir(parents=True,exist_ok=True)
with database() as cursor:
    items=[i for i in all_content(cursor) if i['status']=='published']
quizzes=[x for x in items if x['kind']=='quizzes'];labs=[x for x in items if x['kind']=='labs'];challenges=[x for x in items if x['kind']=='challenges'];simulations=[x for x in items if x['kind']=='simulations']
lines=['# Cyber Master — Complete Answer and Solution Guide','','Based on the published project content checked on 10 November 2026. Admin edits made later may change these answers.','','Includes 20 quizzes (120 questions), the main Practice Lab, four additional practice topics, 10 challenges and 10 simulations.','','## How to use this guide','','- Quiz choices are numbered from 1 in their displayed order; the full correct answer is included to avoid ambiguity.','- Enter each exercise command separately in its in-page terminal, in the listed order. These are fictional training commands, not operating-system commands.','- Opening an evidence tab lets you view its contents, but you must also run the listed `read` command to complete the first objective.','- After all seven objectives, enter both expected findings and click **Submit incident report**. Running `verify` alone does not submit the report.','- Sign in before completing managed activities if you want points and progress saved. The original main lab shows its own in-page objective count and XP.','','## 1. All 20 quiz answer keys','','Open **Quiz & Assessment**, select the lesson and quiz, answer all six questions, then choose **Submit quiz**. All six must be correct for completion.']
for number,item in enumerate(quizzes,1):
    lines += ['',f'### Quiz {number:02} — {item["title"]}','']
    for qn,q in enumerate(item['questions'],1):
        lines += [f'{qn}. **{q["prompt"]}**',f'   - **Answer {q["answer"]+1}: {q["choices"][q["answer"]]}**',f'   - Why: {q.get("explanation","")}']
lines += ['','## 2. Main Practice Lab — Red Team × Blue Team','','Open **Practice Lab**. Type these commands one at a time and press **Run** after each.','','1. Select **RED TEAM • RECON**.','2. Run `scope` — confirms the fictional range `10.10.0.0/24`.','3. Run `map` — discovers the fictional web and DNS hosts.','4. Run `scan 10.10.0.20` — displays the preset SSH, HTTP and HTTPS services.','5. Run `simulate ssh-bruteforce` — generates the fictional SSH incident.','6. Select **BLUE TEAM • DEFEND**.','7. Run `logs` — reviews 47 failed sign-ins from `203.0.113.45` to `10.10.0.20:22`.','8. Run `contain 10.10.0.20` — records simulated host containment.','9. Run `report` — submits the fictional incident summary.','','**Expected result:** `7 / 7 complete`, 700 in-page XP and the `LAB COMPLETE` terminal message. The finding is suspected SSH password-guessing activity. Switching team modes is a workflow aid; the objective sequence is enforced by command prerequisites.','','### Additional practice topics','','These four managed topics appear below the main lab. Open each topic, select the answer below, then click **Check answers**.']
for i,item in enumerate(labs,1):
    lines += ['',f'#### {i}. {item["title"]}','']
    for q in item['questions']:
        lines += [f'- Question: {q["prompt"]}',f'- **Correct choice {q["answer"]+1}: {q["choices"][q["answer"]]}**',f'- Why: {q.get("explanation","")}']
for heading,activities in [('3. All 10 challenge solutions',challenges),('4. All 10 simulation solutions',simulations)]:
    lines += ['',f'## {heading}','','Open the matching activity from its catalog. Complete these commands in order, then submit the findings shown. Commands are checked in sequence; skipping to containment or verification will be rejected.']
    for i,item in enumerate(activities,1):
        spec=item['range'];lines += ['',f'### {i:02}. {item["title"]}','',spec['brief'],'','| Step | Objective | Enter this command |','| --- | --- | --- |']
        for j,task in enumerate(spec['tasks'],1):
            lines += [f'| {j} | {task["label"]} | `{task["command"]}` |']
        lines += ['','**Final report fields**','',f'- **Decisive indicator:** `{spec["report"]["indicator"]}`',f'- **Affected asset or account:** `{spec["report"]["asset"]}`','- Click **Submit incident report**.','',f'**Why this solves it:** {spec["debrief"]}']
lines += ['','## Completion checklist','','- All 20 quizzes: six correct answers per quiz.','- Main Practice Lab: seven completed objectives and the LAB COMPLETE message.','- Each additional lab topic: successful Check answers feedback.','- Each challenge and simulation: seven completed objectives, correct report fields and a successful submitted-report message.','- Signed-in completion records are awarded once per activity; replaying does not award duplicate points.','']
path=out/'Cyber_Master_Complete_Answers_and_Solutions.md';path.write_text('\n'.join(lines),encoding='utf-8')
# Verify the exported answer key and walkthroughs against the current grader without saving learner records.
client=create_app().test_client()
for item in quizzes+labs:
    result=client.post(f"/api/content/{item['kind']}/{item['id']}/submit",json={'answers':[q['answer'] for q in item['questions']]})
    assert result.status_code==200 and result.json['passed'],result.data
for item in challenges+simulations:
    transcript=[]
    for task in item['range']['tasks']:
        result=client.post(f"/api/content/{item['kind']}/{item['id']}/command",json={'command':task['command'],'commands':transcript})
        assert result.status_code==200 and result.json['accepted'],result.data
        transcript.append(task['command'])
    result=client.post(f"/api/content/{item['kind']}/{item['id']}/submit",json={'commands':transcript,'report':item['range']['report']})
    assert result.status_code==200 and result.json['passed'],result.data
assert len(quizzes)==20 and sum(len(i['questions']) for i in quizzes)==120
assert len(challenges)==len(simulations)==10
print(f'Created {path.name}: 120 quiz answers, {len(labs)} practice topic keys and 20 seven-step walkthroughs. All exported answers and exercise submissions passed the current grader.')
