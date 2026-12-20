"""Validate editable, fixed-response training ranges."""
import re

def validate_range(value, kind):
    if not isinstance(value, dict) or kind not in ('simulations', 'challenges'):
        raise ValueError('Hands-on activities are available for simulations and challenges.')
    def text(obj,key,limit):
        result=obj.get(key)
        if not isinstance(result,str) or not result.strip() or len(result)>limit:
            raise ValueError(f'Hands-on {key} must contain 1–{limit} characters.')
        return result.strip() if key!='content' else result
    if type(value.get('guided')) is not bool:
        raise ValueError('Choose whether to show command hints.')
    files=value.get('files'); tasks=value.get('tasks'); report=value.get('report')
    if not isinstance(files,list) or not 1<=len(files)<=20:
        raise ValueError('Add 1–20 evidence files.')
    if not isinstance(tasks,list) or not 1<=len(tasks)<=30:
        raise ValueError('Add 1–30 ordered objectives.')
    cleaned_files=[];names=set()
    for file in files:
        if not isinstance(file,dict):raise ValueError('Each evidence file needs a name and content.')
        name=text(file,'name',100)
        if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*',name):raise ValueError('Evidence names may use letters, numbers, dots, underscores and hyphens.')
        if name.casefold() in names:raise ValueError('Evidence file names must be unique.')
        names.add(name.casefold());cleaned_files.append(dict(name=name,content=text(file,'content',15000)))
    cleaned_tasks=[];commands=set()
    for index,task in enumerate(tasks):
        if not isinstance(task,dict):raise ValueError('Each objective needs a label, command and result.')
        command=text(task,'command',500)
        if '\n' in command or '\r' in command or command.casefold() in ('help','files'):
            raise ValueError('Objective commands must be single lines and cannot be help or files.')
        if command.casefold() in commands:raise ValueError('Use a different command for each objective.')
        commands.add(command.casefold())
        if command.casefold().startswith('read ') and command[5:].casefold() not in names:
            raise ValueError('A read command must refer to an evidence file in this activity.')
        cleaned_tasks.append(dict(id=f'step-{index+1}',label=text(task,'label',300),command=command,output=text(task,'output',15000)))
    if not isinstance(report,dict):raise ValueError('Enter the expected incident findings.')
    return dict(version=1,brief=text(value,'brief',5000),files=cleaned_files,tasks=cleaned_tasks,
                guided=value['guided'],debrief=text(value,'debrief',5000),
                report=dict(indicator=text(report,'indicator',500),asset=text(report,'asset',500)))
