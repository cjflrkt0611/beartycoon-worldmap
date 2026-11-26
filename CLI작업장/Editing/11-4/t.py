r"""11-4 서버 시험 도구(세계는 QA/11-4/srv 사본만 씀, saves 안 읽음)
  t.py setup            : 시험 서버 폴더 만들기(지역 = 09-3c 원본 사본 snap0의 r.6.6, level.dat·data = 09-3c 시험 세계에서, 설치 기록 저장은 뺌)
  t.py pack             : 데이터팩만 새 생성본으로 교체
  t.py cmd <원본.txt> <번호> : '#poll N 표지'를 펼쳐 in/<번호>.txt 로 넣기
  t.py snap <이름>      : 지금 r.6.6 사본 → QA/11-4/<이름>
  t.py wait <정규식> [개수] [초] : out.log 에 새 줄이 나올 때까지
"""
import os, re, shutil, sys, time
from pathlib import Path
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
Q = WS / 'QA' / '11-4'; SRV = Q / 'srv'; WD = SRV / 'world'
RG = 'dimensions/minecraft/overworld/region/r.6.6.mca'
mode = sys.argv[1]
if mode == 'setup':
    if SRV.exists(): print('이미 있음', SRV); sys.exit()
    (WD / 'dimensions/minecraft/overworld/region').mkdir(parents=True)
    old = WS / 'QA/09-3c/srv/world'
    shutil.copy2(old / 'level.dat', WD / 'level.dat')
    shutil.copytree(old / 'data', WD / 'data', ignore=lambda d, fs: [f for f in fs if f.startswith('command_storage')])
    shutil.copy2(WS / 'QA/09-3c/snap0/r.6.6.mca', WD / RG)
    (SRV / 'in').mkdir()
    for f in ('drv.py', 'cp.txt', 'server.properties'):
        shutil.copy2(WS / 'Source/09-3c_시험' / f, SRV / f)
    (SRV / 'eula.txt').write_text('eula=true\n')
    shutil.copytree(WS / 'Editing/08-0_설치팩/bt_place', WD / 'datapacks/bt_place')
    print('준비', SRV, sorted(os.listdir(WD / 'data')))
elif mode == 'pack':
    dp = WD / 'datapacks/bt_place'
    if dp.exists(): shutil.rmtree(dp)
    shutil.copytree(WS / 'Editing/08-0_설치팩/bt_place', dp); print('데이터팩 교체')
elif mode == 'packv2':          # 시간 비교용: 예전 판(11-2 생성본 백업) + 지역을 기준 사본으로 되돌림(서버 꺼진 뒤)
    dp = WD / 'datapacks/bt_place'
    if dp.exists(): shutil.rmtree(dp)
    shutil.copytree(WS / '백업/11-4/bt_place_v2', dp)
    shutil.copy2(Q / 'base' / 'r.6.6.mca', WD / RG); print('예전 판 데이터팩 + 기준 지역')
elif mode == 'keeplog':        # out.log → QA/11-4/<이름>.log (서버를 다시 켜면 out.log가 새로 써지므로)
    shutil.copy2(SRV / 'out.log', Q / f'{sys.argv[2]}.log'); print('로그 보관', sys.argv[2])
elif mode == 'cmd':
    src, no = sys.argv[2], sys.argv[3]; out = []
    for l in open(src, encoding='utf8').read().splitlines():
        if l.startswith('#poll '):
            _, n, tag = l.split()
            for _ in range(int(n)):
                out += ['#wait 0.5', f'execute unless entity @e[type=minecraft:marker,tag=bt_busy] run say {tag}']
        else: out.append(l)
    tmp = SRV / 'in' / f'_{no}.tmp'; tmp.write_text('\n'.join(out) + '\n', encoding='utf8')
    os.replace(tmp, SRV / 'in' / f'{no}.txt'); print('넣음', no, len(out), '줄')
elif mode == 'snap':
    d = Q / sys.argv[2]; d.mkdir(parents=True, exist_ok=True)
    shutil.copy2(WD / RG, d / 'r.6.6.mca'); print('사본', d)
elif mode == 'wait':
    pat = re.compile(sys.argv[2]); need = int(sys.argv[3]) if len(sys.argv) > 3 else 1; lim = float(sys.argv[4]) if len(sys.argv) > 4 else 300
    t0 = time.time(); LOG = SRV / 'out.log'
    while True:
        try: L = open(LOG, encoding='utf8', errors='replace').read().splitlines()
        except FileNotFoundError: L = []
        hits = [l for l in L if pat.search(l)]
        if len(hits) >= need:
            print(f'OK {time.time()-t0:.1f}s'); [print(h[:700]) for h in hits[-6:]]; break
        if time.time() - t0 > lim:
            print('TIMEOUT'); [print(l[:300]) for l in L[-15:]]; break
        time.sleep(0.5)
