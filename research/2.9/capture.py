from pathlib import Path
import os,sys,time,fcntl,hashlib,struct,datetime,re,shutil,json
game=Path.home()/'Documents/Paradox Interactive/Hearts of Iron IV'
title='World Ablaze — 1946 Cutoff 2.9 RC1'
root=game/'WA1946-backups/runs-2.9-RC1'
live=game/'mod/wa_1946_cutoff_290'
def header(b,name=title):
 if name.encode() not in b or b'World Ablaze (9.6)' not in b:return
 if not b.startswith(b'HOI4bin'):return
 m=re.search(rb'\x80;\x01\x00\x0f\x00\x24\x00([0-9a-f-]{36})',b)
 i=b.find(b'J(\x01\x00\x0c\x00')
 if not m or i<0:return
 y,r=divmod(struct.unpack_from('<i',b,i+6)[0],8760)
 d=datetime.date(2001,1,1)+datetime.timedelta(days=r//24)
 if not 1936<=y-5000<=1960:return
 return m[1].decode(),f'{y-5000:04}-{d.month:02}-{d.day:02}'
def head(f):
 with f.open('rb') as x:return x.read(4096)
def test():
 src=game/'WA1946-backups/runs-2.8-2026-12-14/saves'
 runs={}
 for f in src.glob('*/*.hoi4'):
  b=head(f)
  assert header(b)==None
  p=header(b,'World Ablaze — 1946 Cutoff 2.8')
  if not p: continue
  assert p[0]==f.parent.name
  runs.setdefault(p[0],set()).add(p[1])
 print('2.8 validation',len(runs),[len(r) for r in runs.values()],'RC1 accepted: 0',flush=True)
 assert len(runs)==4
def ident(s):return s.st_ino,s.st_size,s.st_mtime_ns
def checksum(f):
 h=hashlib.sha256()
 with f.open('rb') as x:
  for b in iter(lambda:x.read(1024*1024),b''): h.update(b)
 return h.hexdigest()
def verify():
 for l in (root/'files.sha256').read_text().splitlines():
  h,k=l.split('  ',1)
  if checksum(live/k)!=h:raise RuntimeError('RC1 changed '+k)
def run():
 lock=(root/'capture.lock').open('a')
 fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 verify()
 print('Ready',title,datetime.datetime.now(),flush=True)
 seen={}
 last=time.monotonic()
 while not (root/'STOP').exists() and time.monotonic()-last<12*3600:
  for f in (game/'save games').glob('*.hoi4'):
   try:
    if f.is_symlink():continue
    s=f.stat()
    if seen.get(f)==ident(s) or time.time_ns()-s.st_mtime_ns<300000000:continue
    info=header(head(f))
    if not info:seen[f]=ident(s);continue
    uid,date=info
    dest=root/'saves'/uid
    dest.mkdir(exist_ok=True,parents=True)
    name=dest/(date+'_'+str(s.st_mtime_ns)+('_autosave' if 'autosave' in f.name else '_manual')+'.hoi4')
    if name.exists():seen[f]=ident(s);continue
    if shutil.disk_usage(root).free < 10*1024**3:raise RuntimeError('Low disk space')
    tmp=name.with_suffix('.part')
    shutil.copyfile(f,tmp)
    if ident(f.stat())!=ident(s) or tmp.stat().st_size!=s.st_size or header(head(tmp))!=info:
     tmp.unlink(missing_ok=True)
     continue
    h=checksum(tmp)
    tmp.replace(name)
    with (root/'manifest.jsonl').open('a') as out:
     out.write(json.dumps(dict(game_id=uid,date=date,file=str(name.relative_to(root)),size=s.st_size,sha256=h,version=title))+'\n')
    seen[f]=ident(s)
    print(uid,date,name.name,flush=True)
    last=time.monotonic()
   except FileNotFoundError:continue
  time.sleep(0.2)
if __name__=='__main__':
 if '--test' in sys.argv:test()
 else:run()
