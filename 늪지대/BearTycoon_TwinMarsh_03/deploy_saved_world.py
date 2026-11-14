from pathlib import Path
import hashlib,json,os,struct
import msvcrt
from datetime import datetime,timezone

root=Path(__file__).resolve().parent
source=root/'exports/BearTycoon_TwinMarsh_04/dimensions/minecraft/overworld/region'
target=Path.home()/'AppData/Roaming/.minecraft/saves/BearTycoon_TwinMarsh_03'
assert target.is_dir() and (target/'level.dat').is_file()
assert source.is_dir()
session_lock=None
if (target/'session.lock').exists():
 session_lock=open(target/'session.lock','r+b')
 try:msvcrt.locking(session_lock.fileno(),msvcrt.LK_NBLCK,1)
 except OSError:raise SystemExit('WORLD_IN_USE: Exit this Minecraft world before applying changes. No world files were modified.')
backup=root/'backups'/('installed_world_'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'))
backup.mkdir(parents=True,exist_ok=False)

def records(blob):
 result={}
 for i in range(1024):
  off=int.from_bytes(blob[i*4:i*4+3],'big')*4096
  if off:
   size=int.from_bytes(blob[off:off+4],'big')
   assert off+4+size<=len(blob)
   result[i]=(blob[off:off+4+size],blob[4096+i*4:4100+i*4])
 return result

report=[]
for path in sorted(source.glob('*.mca')):
 dst=target/'dimensions/minecraft/overworld/region'/path.name
 old=dst.read_bytes() if dst.exists() else bytes(8192)
 (backup/path.name).write_bytes(old)
 original=records(old);replacement=records(path.read_bytes());merged={**original,**replacement}
 header=bytearray(8192);body=bytearray();sector=2
 for i,(record,stamp) in sorted(merged.items()):
  count=(len(record)+4095)//4096
  assert count<256
  header[i*4:i*4+4]=sector.to_bytes(3,'big')+bytes([count])
  header[4096+i*4:4100+i*4]=stamp
  body+=record+bytes(count*4096-len(record));sector+=count
 output=header+body
 tmp=dst.with_suffix('.mca.codex_pending')
 tmp.write_bytes(output);os.replace(tmp,dst)
 actual=records(dst.read_bytes())
 assert all(actual[i][0]==v[0] for i,v in replacement.items())
 assert all(actual[i][0]==v[0] for i,v in original.items() if i not in replacement)
 report.append({'region':path.name,'updated_chunks':len(replacement),'preserved_other_chunks':len(original.keys()-replacement.keys()),'sha256':hashlib.sha256(output).hexdigest()})
manifest={'target':str(target),'backup':str(backup),'regions':report,'updated_chunks':sum(r['updated_chunks'] for r in report),'player_and_level_files_modified':False}
(backup/'deployment.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
(root/'exports/installed_world.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
print(json.dumps(manifest,ensure_ascii=False,indent=2))
