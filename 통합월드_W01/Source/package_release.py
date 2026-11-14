from common import *
import zipfile,time
from concurrent.futures import ThreadPoolExecutor
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(4<<20),b''):h.update(chunk)
 return h.hexdigest()
def package(name,files,base):
 p=D/name
 with zipfile.ZipFile(p,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=3,allowZip64=True) as z:
  for i,f in enumerate(files):
   z.write(f,f.relative_to(base).as_posix())
   if f.stat().st_size>100_000_000:print('PACKED',name,f.relative_to(D),flush=True)
 print('CRC START',name,flush=True)
 with zipfile.ZipFile(p) as z:
  assert z.testzip() is None
  names=z.namelist()
  assert len(names)==len(set(names));assert not any(n.startswith('/') or '..' in Path(n).parts for n in names)
  if 'Play' in name:
   assert 'BearTycoon_W01_6000/level.dat' in names
   assert sum(n.endswith('.mca') for n in names)==144
   assert all(n.startswith('BearTycoon_W01_6000/') for n in names)
  else:
   for n in ['Source/rebuild.py','Editing/Sources/F/voxels.npy','Editing/Sources/TM/voxels.npy','Inputs/.complete']:
    assert '통합월드_W01/'+n in names
 out={'file':name,'bytes':p.stat().st_size,'sha256':sha(p),'files':len(names),'crc_all_members':'PASS','folder_structure':'PASS'};print('PACKAGE PASS',out,flush=True);return out
def main():
 assert json.loads((D/'QA/engine_result.json').read_text())['exit_code']==0
 world=D/'Minecraft/BearTycoon_W01_6000';play=sorted(p for p in world.rglob('*') if p.is_file() and p.name!='session.lock')
 editing=[]
 for folder in ['Source','Editing','Inputs','QA','Reference','Preview']:
  for p in (D/folder).rglob('*'):
   if not p.is_file():continue
   rel=p.relative_to(D)
   if any(x in rel.parts for x in ['.deps','__pycache__','.engine']):continue
   if folder=='Preview' and not p.name.startswith('W01_Actual_'):continue
   if folder=='QA' and p.suffix in ['.log','.txt'] and p.name not in ['engine_26_2.log','engine_compile.log']:continue
   if p.name in ['package_integrity.json']:continue
   editing.append(p)
 editing.extend(p for p in D.iterdir() if p.is_file() and p.suffix in ['.md','.csv','.txt'] and p.name!='SHA256SUMS.txt')
 with ThreadPoolExecutor(max_workers=2) as pool:
  jobs=[pool.submit(package,'BearTycoon_W01_Play_6000.zip',play,world.parent),pool.submit(package,'BearTycoon_W01_Editing.zip',sorted(editing),D.parent)]
  reports=[f.result() for f in jobs]
 savejson(D/'QA/package_integrity.json',{'packages':reports});(D/'SHA256SUMS.txt').write_text(''.join(f"{r['sha256']}  {r['file']}\n" for r in reports));print('ALL PACKAGES VERIFIED',flush=True)
if __name__=='__main__':main()
