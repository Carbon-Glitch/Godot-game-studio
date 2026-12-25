#!/usr/bin/env python3
"""Local Godot studio helpers. No cloud services or installed upstream plugins required."""
from __future__ import annotations
import argparse, datetime as dt, hashlib, json, os, pathlib, re, shutil, subprocess, sys

ROOT=pathlib.Path(__file__).resolve().parent.parent
EXIT={'passed':0,'failed':1,'skipped':2,'unavailable':3}
ERRORS=re.compile(r'(?m)^\s*(?:SCRIPT ERROR:|ERROR:|Parse Error:)')

def now(): return dt.datetime.now(dt.timezone.utc).isoformat()
def read_json(path): return json.loads(pathlib.Path(path).read_text(encoding='utf-8-sig'))
def write_json(path,value):
 p=pathlib.Path(path); p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
def digest(path): return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()
def result(status,**kwargs): return {'status':status,'timestamp':now(),**kwargs}

def engine_binary(explicit=None):
 if explicit and not pathlib.Path(explicit).is_file(): raise RuntimeError(f'Explicit Godot executable does not exist: {explicit}')
 candidates=[explicit,os.environ.get('GODOT_BIN'),shutil.which('godot'),shutil.which('godot4')]
 for candidate in candidates:
  if candidate and pathlib.Path(candidate).is_file(): return str(pathlib.Path(candidate).resolve())
 raise RuntimeError('Godot executable unavailable. Pass --godot or set GODOT_BIN; no checks were run.')

def run_engine(binary,args,timeout=60):
 command=[binary,*map(str,args)]
 try:
  p=subprocess.run(command,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=timeout)
  text=p.stdout+'\n'+p.stderr
  return {'command':command,'returncode':p.returncode,'errors':ERRORS.findall(text),'log':text}
 except subprocess.TimeoutExpired as exc:
  def decode(v): return v.decode('utf-8',errors='replace') if isinstance(v,bytes) else (v or '')
  return {'command':command,'returncode':None,'timeout':True,'errors':['engine timeout'],'log':decode(exc.stdout)+decode(exc.stderr)}

def require_project(path,platform='godot'):
 project=pathlib.Path(path).resolve()
 markers={'godot':['project.godot'],'web':['package.json','index.html'],'any':['project.godot','package.json','index.html']}[platform]
 if not any((project/name).is_file() for name in markers): raise RuntimeError(f'No {platform} project marker in {project}: {markers}')
 return project

def init_project(args):
 platform=getattr(args,'platform','godot')
 project=require_project(args.project,platform)
 folder=project/'docs/studio'; folder.mkdir(parents=True,exist_ok=True)
 created=[]; preserved=[]
 data={
  'project.json':json.dumps({'schema_version':1,'platform':platform,'project_root':'../..','genre':'2d-action-roguelike','language':'project-defined','paths':{'vision':'docs/studio/vision.md','decisions':'docs/studio/decisions.md','tasks':'docs/studio/tasks.json','style':'docs/studio/style.md'},'runtime':({'snapshot_method':'studio_probe_snapshot','input_path':'InputMap'} if platform=='godot' else {'snapshot_method':'project-defined','input_path':'browser keyboard/pointer','clock':'project-defined'})},ensure_ascii=False,indent=2)+'\n',
  'tasks.json':json.dumps({'schema_version':1,'tasks':[]},ensure_ascii=False,indent=2)+'\n',
  'vision.md':'# 游戏设计意图\n\n记录已有或本次确认的核心体验、操作与取舍、设计支柱和明确不做的内容。未经确认的内容单列为假设。\n',
  'decisions.md':'# 决策记录\n\n按任务记录日期、选择、理由、影响与证据。旧记录不为新结论改写。\n',
  'style.md':'# 项目语体与视觉方向\n\n维护实际参考、借鉴点、选中的文案样稿、人物声音与资产规格。暂定与定稿分开。\n',
 }
 for name,text in data.items():
  target=folder/name
  if target.exists(): preserved.append(str(target))
  else: target.write_text(text,encoding='utf-8'); created.append(str(target))
 return result('passed',project=str(project),created=created,preserved=preserved,scope='studio records only; existing design and project configuration unchanged')

def attach_runtime(args):
 project=require_project(args.project)
 folder=project/'tools/indie_studio'; folder.mkdir(parents=True,exist_ok=True)
 files=[]
 for name in ['probe.gd','resource_export.gd']:
  source=ROOT/'assets/runtime'/name; target=folder/name
  if target.exists() and digest(target)!=digest(source):
   return result('failed',reason=f'Existing helper differs: {target}; inspect and migrate explicitly, no overwrite performed.')
 for name in ['probe.gd','resource_export.gd']:
  source=ROOT/'assets/runtime'/name; target=folder/name
  if not target.exists(): shutil.copy2(source,target)
  files.append({'path':str(target),'sha256':digest(target)})
 return result('passed',files=files,scope='helpers only; no autoload, hook, input action, or project setting added')

def engine_version(binary):
 run=run_engine(binary,['--version'],15)
 if run['returncode']!=0: raise RuntimeError('Could not read Godot version: '+run['log'])
 return run['log'].strip()

def check_project(args):
 project=require_project(args.project); binary=engine_binary(args.godot)
 runs=[run_engine(binary,['--headless','--path',project,'--editor','--import','--quit'],args.timeout)]
 if runs[0]['returncode']==0 and not runs[0]['errors']:
  for name in args.script or []:
   script=pathlib.Path(name)
   if not script.is_absolute(): script=project/script
   script=script.resolve()
   if not script.is_relative_to(project): raise ValueError('Script must belong to the specified project')
   runs.append(run_engine(binary,['--headless','--path',project,'--check-only','--script','res://'+script.relative_to(project).as_posix()],args.timeout))
 status='failed' if any(r['returncode']!=0 or r['errors'] for r in runs) else 'passed'
 return result(status,engine=engine_version(binary),project=str(project),checks=runs,evidence={'import_and_requested_scripts':status,'gameplay':'not_measured','visual':'not_measured'})

def runtime_command(args,mode):
 project=require_project(args.project); binary=engine_binary(args.godot)
 helper='probe.gd' if mode=='probe' else 'resource_export.gd'
 script=project/'tools/indie_studio'/helper
 if not script.exists(): return result('unavailable',reason='Runtime helpers not attached. Run attach-runtime for this project first.')
 report=pathlib.Path(args.report).resolve() if args.report else project/'docs/studio/runs'/f'{mode}-{dt.datetime.now().strftime("%Y%m%d-%H%M%S-%f")}.json'
 report.parent.mkdir(parents=True,exist_ok=True)
 raw=report.with_suffix('.engine.json')
 if raw.exists(): raise ValueError(f'Refusing to consume stale engine result: {raw}')
 command=['--headless','--path',project,'--fixed-fps','60','--script','res://'+script.relative_to(project).as_posix(),'--','--result',raw]
 if mode=='probe':
  scenario=pathlib.Path(args.scenario).resolve()
  command+=['--scenario',scenario]
 else: command+=['--resource',args.resource]
 run=run_engine(binary,command,args.timeout)
 engine_data=read_json(raw) if raw.exists() else None
 if not engine_data:
  output=result('failed',reason='Engine produced no result; see log',engine=engine_version(binary),run=run)
 else:
  status=engine_data.get('status','failed')
  if run['errors'] or run['returncode'] not in (0,2,3): status='failed'
  if run.get('timeout'): status='unavailable'
  output=result(status,engine=engine_version(binary),project=str(project),engine_result=engine_data,run=run)
  if mode=='probe':
   output['scenario_sha256']=digest(scenario)
   replay=report.with_suffix('.scenario.json'); shutil.copy2(scenario,replay)
   output['replay_scenario']=str(replay)
   output['evidence']={'input_path':'Input.parse_input_event / InputMap','functional':status,'visual':'not_measured','fun':'not_measured'}
  else:
   if args.resource.startswith('res://'):
    resource=project/args.resource[6:]
    if resource.is_file(): output['resource_sha256']=digest(resource)
   output['data']=engine_data.get('data')
 log=report.with_suffix('.log'); log.write_text(run.pop('log'),encoding='utf-8')
 output['log_path']=str(log); output['report_path']=str(report)
 write_json(report,output)
 return output

def validate_tasks(args):
 project=require_project(args.project,'any'); path=project/'docs/studio/tasks.json'
 if not path.exists(): return result('unavailable',reason='Studio tasks not initialized')
 payload=read_json(path); tasks=payload.get('tasks',[]); ids=[t.get('id') for t in tasks]; problems=[]
 if len(set(ids))!=len(ids): problems.append('Duplicate task IDs')
 for task in tasks:
  for field in ['id','title','owner','status','depends_on','done_when','evidence']:
   if field not in task: problems.append(f'{task.get("id","?")}: missing {field}')
  if task.get('status') not in ['planned','active','blocked','done']: problems.append(f'{task.get("id")}: invalid status')
  if task.get('status')=='done' and not task.get('evidence'): problems.append(f'{task.get("id")}: done without evidence')
  for dep in task.get('depends_on',[]):
   if dep not in ids: problems.append(f'{task.get("id")}: unknown dependency {dep}')
 return result('failed' if problems else 'passed',task_count=len(tasks),problems=problems,scope='task contract; does not verify the evidence itself')

def main():
 parser=argparse.ArgumentParser(description=__doc__)
 sub=parser.add_subparsers(dest='command',required=True)
 for name in ['init','attach-runtime','tasks','check','probe','export-resource']:
  p=sub.add_parser(name); p.add_argument('--project',required=True)
  if name=='init': p.add_argument('--platform',choices=['godot','web'],default='godot')
  if name in ['check','probe','export-resource']:
   p.add_argument('--godot'); p.add_argument('--timeout',type=int,default=60); p.add_argument('--report')
  if name=='check': p.add_argument('--script',action='append')
  if name=='probe': p.add_argument('--scenario',required=True)
  if name=='export-resource': p.add_argument('--resource',required=True)
 for name in ['assets','balance']:
  p=sub.add_parser(name); p.add_argument('--input',required=True); p.add_argument('--report',required=True)
 args=parser.parse_args()
 try:
  if args.command=='init': output=init_project(args)
  elif args.command=='attach-runtime': output=attach_runtime(args)
  elif args.command=='tasks': output=validate_tasks(args)
  elif args.command=='check': output=check_project(args)
  elif args.command in ['probe','export-resource']: output=runtime_command(args,args.command)
  elif args.command=='assets':
   from studio_assets import audit_assets
   output=audit_assets(args.input,args.report)
  else:
   from studio_balance import analyze
   output=analyze(args.input,args.report)
  if getattr(args,'report',None) and args.command not in ['probe','export-resource','assets','balance']: write_json(args.report,output)
 except (ValueError,RuntimeError,OSError,json.JSONDecodeError) as exc:
  output=result('unavailable' if isinstance(exc,(RuntimeError,FileNotFoundError)) else 'failed',reason=str(exc))
  if getattr(args,'report',None): write_json(args.report,output)
 if hasattr(sys.stdout,'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
 print(json.dumps(output,ensure_ascii=False,indent=2,allow_nan=False))
 return EXIT.get(output['status'],1)

if __name__=='__main__': raise SystemExit(main())
