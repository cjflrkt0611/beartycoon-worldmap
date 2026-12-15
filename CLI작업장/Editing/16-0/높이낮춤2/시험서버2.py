"""낮춘 세계 사본에서 리전 몇 개만 떼어 시험 서버를 만든다(사본은 읽기만). python -I -X utf8 시험서버.py <이름> <포트> <리전,…>"""
import os, sys, shutil; from pathlib import Path
HERE = Path(__file__).resolve().parent; R0 = HERE.parent/'던전반복'; W = HERE.parent/'높이낮춤/세계2/BearTycoon_W07_건축배치'; OW = 'dimensions/minecraft/overworld'
SRV = HERE/sys.argv[1]; WD = SRV/'world'; assert not WD.exists()
for s in ('region', 'entities', 'poi'): (WD/OW/s).mkdir(parents=True)
(SRV/'in').mkdir(); shutil.copy2(W/'level.dat', WD/'level.dat'); shutil.copytree(W/'data', WD/'data'); shutil.copytree(W/'datapacks', WD/'datapacks')
for r in sys.argv[3].split(','):
    for s in ('region', 'entities', 'poi'):
        f = W/OW/s/f'r.{r}.mca'
        if f.exists(): shutil.copy2(f, WD/OW/s/f.name)
shutil.copy2(R0/'서버/cp.txt', SRV/'cp.txt'); (SRV/'eula.txt').write_text('eula=true\n')
(SRV/'server.properties').write_text((R0/'서버/server.properties').read_text(encoding='utf8').replace('server-port=25611', f'server-port={sys.argv[2]}'), encoding='utf8')
print('준비 끝')
