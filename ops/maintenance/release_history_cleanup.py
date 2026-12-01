#!/usr/bin/python3
"""Retire terminal release history, not current installation/control records.

No age/newest exemption. Unknown or unfinished releases, caches and sessions stay.
A shared incoming package is disposable only if SHA-bound to a terminal release
and not referenced by a current installation/approval. No receipt body is copied.
"""
import argparse,contextlib,fcntl,hashlib,importlib.util,json,os,re,stat,time
from pathlib import Path
spec=importlib.util.spec_from_file_location('release_history_base',str(Path(__file__).with_name('rebuildable_cache_cleanup.py')))
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
Unsafe=base.Unsafe
SHA=re.compile(r'[0-9a-f]{64}\Z')
NAME=re.compile(r'versioned-release-(?:([1-9][0-9]*)|local-([0-9a-f]{64}))\.json\Z')
class Paths(base.Paths):
 def __init__(self):
  super().__init__()
  self.api=Path('/home/isp/state/cyf-api-flow');self.web=Path('/home/isp/state/cyf-web-flow')
  self.audit_dir=Path('/home/isp/baks/host-cleanup/release-history')
  self.controls=[self.api/'record.json',self.api/'approval.json',self.web/'record.json']
  self.history_locks=[(self.lock,0o644),(Path('/run/lock/cyf-clear-disk.lock'),0o644),(Path('/tmp/cyf-api-flow-auto-approval-v2.lock'),0o600),(Path('/tmp/cyf-release-api.lock'),0o660),(self.web/'deploy.lock',0o600),(Path('/run/lock/cyf-wuyong-versioned-release.lock'),0o600)]+self.build_locks

def terminal(path,value):
 # One legacy reconciliation receipt has an explicit completed post-hook.
 if re.fullmatch(r'versioned-release-[1-9][0-9]*-reconciliation\.json',path.name) and isinstance(value,dict):
  return value.get('originalVersionedReleaseStatus')=='failed' and value.get('originalFailurePreserved') is True and value.get('schemaPostHook')=='reconciled_existing_equivalent'
 match=NAME.fullmatch(path.name)
 if not match or not isinstance(value,dict) or type(value.get('schema_version')) is not int:return False
 code=value.get('installer_exit_code');status=value.get('status')
 if type(code) is not int or status not in ('verified','failed'):return False
 if (status=='verified')!=(code==0):return False
 if match.group(1):return value.get('schema_version')==1 and str(value.get('run_id'))==match.group(1)
 return value.get('schema_version')==2 and value.get('binding_sha256')==match.group(2)

@contextlib.contextmanager
def locks(paths,inherited=None):
 held=[]
 try:
  for i,(p,mode) in enumerate(paths.history_locks):
   st=p.lstat()
   if not stat.S_ISREG(st.st_mode) or st.st_uid!=0 or st.st_nlink!=1 or stat.S_IMODE(st.st_mode)!=mode:raise Unsafe('unsafe existing lock')
   fd=os.dup(inherited) if i==0 and inherited is not None else os.open(str(p),os.O_RDWR|os.O_NOFOLLOW|os.O_NONBLOCK)
   held.append(fd)
   if base.signature(os.fstat(fd))!=base.signature(st):raise Unsafe('lock identity changed')
   fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
   if base.signature(p.lstat())!=base.signature(st):raise Unsafe('lock path replaced')
  yield
 finally:
  for fd in reversed(held):os.close(fd)

def strings(value):
 if isinstance(value,dict):
  for v in value.values():
   for s in strings(v):yield s
 elif isinstance(value,list):
  for v in value:
   for s in strings(v):yield s
 elif isinstance(value,str):yield value

def controls(paths):
 sigs={};references=set()
 for p in paths.controls:
  value,sig=base.artifact_document(p);sigs[str(p)]=sig
  for text in strings(value):
   if text.startswith('/'):
    references.add(text);references.add(str(Path(text).resolve()))
 return sigs,references

def candidate(paths,p,root,usage):
 s=base.guard(paths,p,root)
 if base.used(usage,p):raise Unsafe('in use')
 return {'path':str(p),'root':str(root),'signature':base.signature(s),'sha256':base.digest(p,base.signature(s)),'allocated_bytes':s.st_blocks*512}

def collect(paths,usage):
 sigs,refs=controls(paths);rows=[];skipped=[];index={}
 base.physical(paths.api)
 for p in sorted(paths.api.glob('versioned-release-*.json')):
  try:
   value,sig=base.artifact_document(p)
   if not terminal(p,value):skipped.append({'path':str(p),'reason':'unfinished/unknown release'});continue
   if str(p) in refs:raise Unsafe('current control reference')
   row=candidate(paths,p,paths.api,usage)
   if row['signature']!=sig:raise Unsafe('record changed')
   row['kind']='terminal-release-record';rows.append(row)
   for key in ('artifact_sha256','package_sha256'):
    digest=value.get(key)
    if isinstance(digest,str) and SHA.fullmatch(digest):index.setdefault(digest,[]).append(row)
  except (OSError,ValueError,Unsafe):skipped.append({'path':str(p),'reason':'unsafe/occupied/invalid record'})
 # Fixed shared download slot only. Never discover task packages, DBs or caches.
 p=paths.api/'incoming/package.tgz';archives=[]
 if os.path.lexists(str(p)):
  try:
   row=candidate(paths,p,paths.api,usage)
   if str(p) in refs:raise Unsafe('current package reference')
   bindings=index.get(row['sha256'],[])
   if not bindings:raise Unsafe('no terminal SHA binding')
   row.update(kind='terminal-release-incoming',bindings=[dict(path=r['path'],signature=r['signature']) for r in bindings]);archives.append(row)
  except (OSError,ValueError,Unsafe):
   # If the package cannot be checked, preserve all binding records for retry.
   blocked={r['path'] for group in index.values() for r in group}
   rows=[r for r in rows if r['path'] not in blocked]
   skipped.append({'path':str(p),'reason':'unsafe/current/unbound package; preserve archive binding records'})
 # Superseded Web downloads need a confirmed online installation SHA binding.
 webindex={}
 for proof in sorted((paths.web/'backups').glob('*/record-before.json')):
  try:
   if not SHA.fullmatch(proof.parent.name):continue
   base.guard(paths,proof,paths.web)
   value,sig=base.artifact_document(proof)
   if value.get('status')!='online_verified' or value.get('phase')!='online_verified':continue
   package=value.get('package',{})
   for digest in [value.get('artifact_sha256'),package.get('sha256') if isinstance(package,dict) else None]:
    if isinstance(digest,str) and SHA.fullmatch(digest):webindex.setdefault(digest,[]).append(dict(path=str(proof),signature=sig))
  except (OSError,ValueError,Unsafe):continue
 for package in sorted((paths.web/'downloads').glob('*/package.tgz')):
  try:
   if not re.fullmatch('[1-9][0-9]*',package.parent.name):continue
   row=candidate(paths,package,paths.web,usage)
   if str(package) in refs:raise Unsafe('current Web package')
   bindings=webindex.get(row['sha256'])
   if not bindings:raise Unsafe('no confirmed online SHA binding')
   row.update(kind='terminal-web-download',bindings=bindings);archives.append(row)
  except (OSError,ValueError,Unsafe):skipped.append({'path':str(package),'reason':'unsafe/current/unbound Web download'})
 return archives+rows,skipped,sigs

def audit(paths,event):
 if not paths.audit_dir.exists():paths.audit_dir.mkdir(mode=0o700)
 base.physical(paths.audit_dir)
 p=paths.audit_dir/'audit.jsonl'
 # Single writer under the host lock, retain only one preceding 16MiB segment.
 if p.exists() and base.regular(p).st_size>=16*1024*1024:
  previous=p.with_name('audit.jsonl.1');d=base.logger.open_parent(p)
  try:
   if os.path.lexists(str(previous)):base.regular(previous)
   os.replace(p.name,previous.name,src_dir_fd=d,dst_dir_fd=d);os.fsync(d)
  finally:os.close(d)
 fd=base.logger.open_log(p)
 try:
  data=(json.dumps(dict(event,timestamp=time.time()),sort_keys=True)+'\n').encode();offset=0
  while offset<len(data):offset+=os.write(fd,data[offset:])
  os.fsync(fd)
 finally:os.close(fd)

def unchanged(paths,expected):
 now,_=controls(paths)
 if now!=expected:raise Unsafe('current installation/control changed')

def unlink(paths,row,expected):
 p=Path(row['path']);root=Path(row['root']);unchanged(paths,expected)
 fresh=base.proc.snapshot(paths.proc);base.guard(paths,p,root)
 if base.used(fresh,p):raise Unsafe('became occupied')
 if base.signature(base.regular(p))!=tuple(row['signature']):raise Unsafe('candidate changed')
 for binding in row.get('bindings',[]):
  if base.signature(base.regular(Path(binding['path'])))!=tuple(binding['signature']):raise Unsafe('terminal binding changed')
 audit(paths,dict(event='intent',path=str(p),sha256=row['sha256'],kind=row['kind'],allocated_bytes=row['allocated_bytes']))
 d=base.logger.open_parent(p)
 try:
  base.guard(paths,p,root)
  if base.signature(os.stat(p.name,dir_fd=d,follow_symlinks=False))!=tuple(row['signature']):raise Unsafe('anchored identity changed')
  if base.digest(p,row['signature'],d)!=row['sha256']:raise Unsafe('anchored digest changed')
  if base.used(base.proc.snapshot(paths.proc),p):raise Unsafe('occupied before unlink')
  unchanged(paths,expected)
  os.unlink(p.name,dir_fd=d);os.fsync(d)
 finally:os.close(d)
 audit(paths,dict(event='removed',path=str(p),sha256=row['sha256'],kind=row['kind'],allocated_bytes=row['allocated_bytes']))

def run(paths,mode='plan',inherited=None):
 with locks(paths,inherited):
  rows,skipped,sigs=collect(paths,base.proc.snapshot(paths.proc));removed=[];blocked=set()
  if mode=='clean':
   for row in rows:
    if row['path'] in blocked:continue
    try:unlink(paths,row,sigs);removed.append(row)
    except (OSError,ValueError,Unsafe):
     blocked.update(b['path'] for b in row.get('bindings',[]))
     skipped.append({'path':row['path'],'reason':'safety recheck stopped; binding records preserved'})
  unchanged(paths,sigs)
  result={'mode':mode,'eligible_files':len(rows),'eligible_bytes':sum(r['allocated_bytes'] for r in rows),'removed_files':len(removed),'removed_records':sum(r['kind']=='terminal-release-record' for r in removed),'removed_packages':sum(r['kind'] in ('terminal-release-incoming','terminal-web-download') for r in removed),'reclaimed_allocated_bytes':sum(r['allocated_bytes'] for r in removed),'skipped':skipped,'current_controls_unchanged':True,'candidates':[dict(path=r['path'],kind=r['kind']) for r in rows]}
  if mode=='clean':audit(paths,dict(event='summary',**{k:v for k,v in result.items() if k!='candidates'}))
  return result

def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('mode',choices=['plan','clean']);parser.add_argument('--host-lock-fd',type=int);args=parser.parse_args()
 try:print(json.dumps(run(Paths(),args.mode,args.host_lock_fd),indent=2));return 0
 except (OSError,ValueError,Unsafe) as exc:print(json.dumps({'stopped':'lock busy or unsafe/incomplete control state; no bypass','error_type':type(exc).__name__}));return 1
if __name__=='__main__':raise SystemExit(main())
