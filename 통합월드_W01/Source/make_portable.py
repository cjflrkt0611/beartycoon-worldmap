"""Copy the exact auxiliary inputs; cached full source volumes are authoritative."""
from common import *
import shutil,re,importlib.metadata
def main():
 target=D/'Inputs';target.mkdir(exist_ok=True);items=set()
 for p in (D/'Source').glob('*.py'):
  if p.name=='make_portable.py':continue
  items.update(re.findall(r"ROOT/'([^']+)'",p.read_text(encoding='utf8')))
 # Dynamic source paths used by export metadata and 04 cylinder restoration.
 items.update([SOURCES['TN'][0]+'/level.dat',SOURCES['TN'][0]+'/data/minecraft/world_gen_settings.dat',SOURCES['T'][0]+'/datapacks/twilight_autumn','늪지대/BearTycoon_TwinMarsh_03/blocks.npy','늪지대/BearTycoon_TwinMarsh_03/block_names.json','늪지대/BearTycoon_TwinMarsh_03/exports/changes_04.json'])
 records=[]
 for rel in sorted(items):
  src=PROJECT_ROOT/rel
  # The directory assignment in routes_objects.py is not a request to copy every export.
  if src.is_dir() and not rel.endswith('twilight_autumn'):continue
  files=list(src.rglob('*')) if src.is_dir() else [src]
  for p in files:
   if not p.is_file():continue
   q=target/p.relative_to(PROJECT_ROOT);q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,q);records.append({'path':q.relative_to(target).as_posix(),'bytes':q.stat().st_size,'sha256':hashlib.sha256(q.read_bytes()).hexdigest()})
 refs=D/'Reference';refs.mkdir(exist_ok=True)
 for name in ['BearTycoon_Island_Arc_Concepts_KO.md','BearTycoon_Island_Arc_3_Concepts.png','BearTycoon_Infill_Concepts_KO.md','BearTycoon_Infill_Concepts_8.png']:
  shutil.copy2(PROJECT_ROOT/name,refs/name)
 src=Path('C:/Users/처리/AppData/Local/Temp/codex-clipboard-395d46b4-b6c8-439d-8287-394d9fe83743.png')
 if src.exists():shutil.copy2(src,refs/'User_Fixed_Layout_Concept.png')
 savejson(target/'manifest.json',records);(target/'.complete').write_text('Auxiliary inputs copied; native volumes in Editing/Sources.\n')
 (D/'requirements.txt').write_text('\n'.join(n+'=='+importlib.metadata.version(n) for n in ['numpy','scipy','Pillow','matplotlib'])+'\n')
 print('PORTABLE INPUTS',len(records),sum(x['bytes'] for x in records),flush=True)
if __name__=='__main__':main()
