r"""11-5 서버 읽기 시험(사본만): srv.py setup | cmd <파일> <번호> | wait <정규식> [n] [초] | stop
세계 = QA/11-4/srv 의 level.dat·data + 작업장 월드의 바뀐 리전 5개 사본, 데이터팩 없음"""
import os, re, shutil, sys, time
from pathlib import Path
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
Q = WS / 'QA/11-5'; SRV = Q / 'srv'; WD = SRV / 'world'
RG = WS / '월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
REGS = ['r.9.2.mca', 'r.9.3.mca', 'r.9.4.mca', 'r.10.2.mca', 'r.10.3.mca']
m = sys.argv[1]
if m == 'setup':
    if SRV.exists(): sys.exit('이미 있음')
    (WD / 'dimensions/minecraft/overworld/region').mkdir(parents=True)
    old = WS / 'QA/11-4/srv/world'
    shutil.copy2(old / 'level.dat', WD / 'level.dat')
    shutil.copytree(old / 'data', WD / 'data', ignore=lambda d, fs: [f for f in fs if f.startswith('command_storage')])
    for r in REGS: shutil.copy2(RG / r, WD / 'dimensions/minecraft/overworld/region' / r)
    (SRV / 'in').mkdir()
    for f in ('drv.py', 'cp.txt', 'server.properties'): shutil.copy2(WS / 'Source/09-3c_시험' / f, SRV / f)
    (SRV / 'eula.txt').write_text('eula=true\n'); print('준비', SRV)
elif m == 'cmd':
    src, no = sys.argv[2], sys.argv[3]
    tmp = SRV / 'in' / f'_{no}.tmp'; tmp.write_text(open(src, encoding='utf8').read(), encoding='utf8'); os.replace(tmp, SRV / 'in' / f'{no}.txt'); print('넣음', no)
elif m == 'wait':
    pat = re.compile(sys.argv[2]); need = int(sys.argv[3]) if len(sys.argv) > 3 else 1; lim = float(sys.argv[4]) if len(sys.argv) > 4 else 300; t0 = time.time()
    while True:
        try: L = open(SRV / 'out.log', encoding='utf8', errors='replace').read().splitlines()
        except FileNotFoundError: L = []
        hits = [l for l in L if pat.search(l)]
        if len(hits) >= need: print(f'OK {time.time() - t0:.1f}s'); [print(h[:400]) for h in hits[-5:]]; break
        if time.time() - t0 > lim: print('TIMEOUT'); [print(l[:300]) for l in L[-10:]]; break
        time.sleep(0.5)
