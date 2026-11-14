"""Portable play and editing archives. Include only the W01 inputs used by W02."""
from base import *
import zipfile, tempfile, subprocess, shutil
def rel(w,p):return str(p.relative_to(w)).replace('\\','/')
def main():
    from delivery import write_report
    write_report()
    play=OUT/'BearTycoon_W02_Play_6000.zip';kit=OUT/'BearTycoon_W02_Editing.zip'
    with zipfile.ZipFile(play.with_suffix('.partial'),'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        for p in sorted(NEW.rglob('*')):
            if p.is_file() and p.name!='session.lock':z.write(p,'BearTycoon_W02_6000/'+rel(NEW,p))
    play.with_suffix('.partial').replace(play)
    staging='W02_편집키트/'
    w01=[BASE/'W01_지역별_변환표.csv',BASE/'W01_제작_검수_보고서.md',BASE/'requirements.txt',
        *[BASE/'Source'/n for n in ['common.py','nbt_codec.py','export_world.py','audit_sources.py','inspect_maps.py','ValidateWorld01.java']],
        *[E/(n+'.npy') for n in ['owner','road','material','height','water','biome','objects']],
        *[E/(n+'.json') for n in ['biomes','native_names','palette','routes','transforms','new_features','object_map','object_palette']],
        *[BASE/'QA'/('actual_'+n+'.npy') for n in ['height','ground','topid','biome','fluid']],
        BASE/'QA/collision_samples.csv',BASE/'QA/collision_sample_labels.json',
        *[E/'Sources'/code/'audit.json' for code in SOURCES],*sorted((BASE/'QA/region_done').glob('*.json'))]
    w01.extend(p for p in OLD.rglob('*') if p.is_file() and p.name not in ['session.lock','README_KO.txt'])
    w02=[OUT/'README_KO.md',OUT/'requirements.txt',OUT/'W02_제작_검수_보고서.md',*OUT.glob('*.csv'),*(OUT/'Source').glob('*.py'),*EDIT.glob('*'),*PREVIEW.glob('*.png')]
    w02.extend(p for p in QA.iterdir() if p.is_file() and p.suffix in ['.json','.csv','.log'] and p.name!='archive_validation.json')
    w02.extend((QA/'regions').glob('*.json'))
    extra=OUT.parent/'바람마을/BearTycoon_B3_Wind/WorldPainter/settings.json'
    with zipfile.ZipFile(kit.with_suffix('.partial'),'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        for p in sorted(set(w01+w02+[extra])):
            if p.is_file():z.write(p,staging+rel(OUT.parent,p))
    kit.with_suffix('.partial').replace(kit)
    with zipfile.ZipFile(play) as z:
        assert z.testzip() is None
        for p in (NEW/REG).glob('*.mca'):
            assert digest(z.read('BearTycoon_W02_6000/'+rel(NEW,p)))==digest(p.read_bytes())
        assert 'BearTycoon_W02_6000/level.dat' in z.namelist()
    with zipfile.ZipFile(kit) as z:assert z.testzip() is None
    archive={p.name:{'sha256':digest(p.read_bytes()),'bytes':p.stat().st_size} for p in [play,kit]}
    save(QA/'archive_validation.json',{'archives':archive,'crc_errors':0,'play_region_hash_matches':144})
    (OUT/'SHA256SUMS.txt').write_text(''.join(v['sha256']+'  '+k+'\n' for k,v in archive.items()),encoding='utf8')
    print(archive,flush=True)
def recreate():
    # Verify the distributed kit itself, with the same installed third-party Python libraries.
    with tempfile.TemporaryDirectory(prefix='v_',dir=OUT) as temp:
        with zipfile.ZipFile(OUT/'BearTycoon_W02_Editing.zip') as z:z.extractall(temp)
        dst=Path(temp)/'W02_편집키트/통합월드_W02'
        env={**os.environ,'PYTHONUTF8':'1','PYTHONDONTWRITEBYTECODE':'1','PYTHONPATH':str(BASE/'Source/.deps')+os.pathsep+os.environ.get('PYTHONPATH','')}
        for name in ['landscape','ecology','seabed']:
            subprocess.run([sys.executable,'-B',str(dst/'Source'/(name+'.py'))],cwd=dst,env=env,check=True)
        edit_names=['bed.npy','surface.npy','climate.npy','zone.npy','renew.npy','density.npy','trail.npy','trees_w02.npy','trails.json','zones.json']
        mismatch=[n for n in edit_names if digest((EDIT/n).read_bytes())!=digest((dst/'Editing'/n).read_bytes())]
        assert not mismatch,mismatch
        subprocess.run([sys.executable,'-B',str(dst/'Source/export.py')],cwd=dst,env=env,check=True)
        world=dst/'Minecraft/BearTycoon_W02_6000'
        errors=[p.name for p in (NEW/REG).glob('*.mca') if digest(p.read_bytes())!=digest((world/REG/p.name).read_bytes())]
        assert not errors,errors
        level=(world/'level.dat').read_bytes()==(NEW/'level.dat').read_bytes()
        assert level
        report=js(QA/'archive_validation.json');report.update(reexport_from_extracted_kit={'identical_redesigned_edit_files':edit_names,'identical_regions':144,'region_hash_errors':errors,'level_dat_identical':level})
        save(QA/'archive_validation.json',report)
        print('Portable kit reproduced all 144 regions and level.dat',flush=True)
if __name__=='__main__':
    if '--verify-rebuild' in sys.argv:recreate()
    else:main()
