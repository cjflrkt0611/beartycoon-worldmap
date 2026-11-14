"""Assemble the two reviewed local deliverables and verify each ZIP member against its source bytes."""
from pathlib import Path
import hashlib,json,zipfile
D=Path(__file__).resolve().parents[1];Q=D/'QA';REGION=D.parent;PROJECT=REGION.parent
def digest(data):return hashlib.sha256(data).hexdigest()
def write_archive(name,files):
 dest=REGION/name;temp=dest.with_suffix('.zip.partial')
 with zipfile.ZipFile(temp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=7) as arc:
  for path,member in files:arc.write(path,member)
 with zipfile.ZipFile(temp) as arc:
  assert arc.testzip() is None
  assert set(arc.namelist())=={member for _,member in files}
  for path,member in files:assert digest(arc.read(member))==digest(path.read_bytes()),member
 temp.replace(dest)
 return dict(file=name,bytes=dest.stat().st_size,entries=len(files),sha256=digest(dest.read_bytes()),crc='pass',member_sha256_comparison='pass')
def main():
 checks=json.loads((Q/'world_checks.json').read_text());assert not any(checks['errors'].values()) and checks['measurements']['chunks']==5120
 engine=(Q/'engine_26_2.log').read_text()
 for message in ('WORLD_LOAD_PASS 26.2 BearTycoon_TN01_Tundra','CHUNK_CODEC_PASS 76','HEIGHT_FIELDS 77824 FAILURES 0','FROZEN_CAP_AND_SOURCE_PASS 96','COLLISION_SHAPE_CHECK 3715 FAILURES 0'):assert message in engine,message
 assert 'height_errors=0 terrain_errors=0 biome_errors=0 water_errors=0' in (Q/'wp_TN01.log').read_text(errors='replace')
 world=D/'Minecraft/BearTycoon_TN01_Tundra';play=[(p,p.relative_to(world.parent).as_posix()) for p in sorted(world.rglob('*')) if p.is_file() and p.name!='session.lock']
 assert len(play)==8 and len([p for p,_ in play if p.suffix=='.mca'])==6
 side=(D/'WorldPainter/BearTycoon_TN01_Tundra.world')
 meta={'release':'TN01','target':'26.2','level_DV':4903,'chunk_DV':4903,'wp_format':'org.pepsoft.anvil.26.1','inputs':{},'editor_sha256':digest(side.read_bytes()),'play_member_sha256':{m:digest(p.read_bytes()) for p,m in play},'outputs':{}}
 ref=list(sorted((D/'References').glob('*'))) if (D/'References').is_dir() else [*sorted(PROJECT.glob('BearTycoon*.md')),REGION/'설원 성채와 얼어붙은 협곡 다리.png']
 for f in ref:meta['inputs'][f.name]=digest(f.read_bytes())
 for f in sorted((D/'WorldPainter').glob('*')):
  if f.is_file() and '.1.world' not in f.name:meta['outputs'][f.name]=digest(f.read_bytes())
 (Q/'release_manifest.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
 edit=[]
 for p in sorted(D.rglob('*')):
  parts=p.relative_to(D).parts
  if not p.is_file() or parts[0] in ('Minecraft','References') or any(s.startswith('.') or s=='__pycache__' for s in parts):continue
  if p.name in ('editor_probe.log','engine_compile.log') or p.name.endswith('.1.world'):continue
  edit.append((p,'TN01/'+p.relative_to(D).as_posix()))
 edit.extend((p,'TN01/References/'+p.name) for p in ref)
 report=[write_archive('BearTycoon_TN01_Tundra_Play.zip',play),write_archive('BearTycoon_TN01_Tundra_Editing.zip',edit)]
 (REGION/'TN01_SHA256.txt').write_text(''.join(r['sha256']+'  '+r['file']+'\n' for r in report),encoding='utf8')
 print(json.dumps(report,indent=2))
if __name__=='__main__':main()

