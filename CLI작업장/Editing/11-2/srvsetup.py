r"""11-2 서버 시험 준비: 통합31차 사본 + 새 설치팩 → QA\11-2\srv\world, 명령 파일 in\t0.txt(세우기·건물마다 블록 한 칸 확인).
python -I -X utf8 srvsetup.py world | cmds | read
"""
import json, os, re, shutil, sys
ROOT = r'C:\Users\처리\Desktop\베어타이쿤 월드맵'
sys.path.insert(0, os.path.join(ROOT, 'review', 'claude', '07-1_경유구조물'))
WS = os.path.join(ROOT, 'CLI작업장')
SRC = os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_건축물확인용_통합31차')
Q = os.path.join(WS, 'QA', '11-2'); SRV = os.path.join(Q, 'srv'); WD = os.path.join(SRV, 'world')
LAY = json.load(open(os.path.join(WS, 'Editing', '11-2', '확인맵_배치_통합31차.json'), encoding='utf-8'))
GY = -60
step = sys.argv[1]
if step == 'world':
    if os.path.exists(WD):
        raise SystemExit('이미 있음 ' + WD)
    shutil.copytree(SRC, WD)
    shutil.copytree(os.path.join(WS, 'Editing', '08-0_설치팩', 'bt_place'), os.path.join(WD, 'datapacks', 'bt_place'))
    os.makedirs(os.path.join(SRV, 'in'), exist_ok=True)
    for f in ('drv.py', 'cp.txt', 'server.properties'):
        shutil.copy2(os.path.join(WS, 'Source', '09-3c_시험', f), os.path.join(SRV, f))
    open(os.path.join(SRV, 'eula.txt'), 'w').write('eula=true\n')
    s = open(os.path.join(WS, 'Editing', '09-3d', 'waitlog.py'), encoding='utf8').read().replace(r'QA\09-3d', r'QA\11-2')
    open(os.path.join(WS, 'Editing', '11-2', 'waitlog.py'), 'w', encoding='utf8').write(s)
    print('준비', sorted(os.listdir(os.path.join(WD, 'datapacks'))))
if step == 'cmds':
    from schemlib import read_schem
    SCH = os.path.expandvars(r'%APPDATA%\.minecraft\shader-instance-26.2\config\worldedit\schematics')
    E = {'az_': os.path.join(WS, 'Editing', '10-1', 'schem'), 'kd_': os.path.join(WS, 'Editing', '10-2', 'schem')}
    chk, probes = [], {}
    for s in LAY['구조물']:
        k = s['이름']
        if k == 'lob5_town':
            continue
        b = read_schem(os.path.join(E.get(k[:3], SCH), f'bt_{k}.schem'))
        b = {p: v for p, v in b.items() if GY + p[1] >= -64}
        # 가장 높은 칸 하나 + 가장 낮은 칸 하나(땅 아래 잘림 확인)
        hi = max(b, key=lambda p: (p[1], p[0], p[2])); lo = min(b, key=lambda p: (p[1], p[0], p[2]))
        for tag, p in (('hi', hi), ('lo', lo)):
            w = (p[0] + s['원점'][0], p[1] + GY, p[2] + s['원점'][2])
            nm = b[p].split('[')[0].split('{')[0]
            probes[f'{k}:{tag}'] = [*w, nm]
            chk.append(f'execute if block {w[0]} {w[1]} {w[2]} {nm} run say PROBE_OK {k}:{tag}')
            chk.append(f'execute unless block {w[0]} {w[1]} {w[2]} {nm} run say PROBE_NO {k}:{tag}')
    L = json.load(open(os.path.join(WS, 'Editing', '11-2', 'locate.json'), encoding='utf-8'))
    for k in ('sluice_a_레버', 'sluice_b_레버'):
        x, y, z, st = L[k][0]
        chk.append(f'execute if block {x} {y} {z} {st} run say PROBE_OK {k}')
        chk.append(f'execute unless block {x} {y} {z} {st} run say PROBE_NO {k}')
    json.dump(probes, open(os.path.join(Q, 'probes.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    xs = LAY['범위']
    t0 = ['function bt_show:build', '#wait 90', 'say BUILT_WAIT_DONE']
    fl = [f'forceload add {x} {z} {min(x + 239, xs[2])} {min(z + 239, xs[3])}' for x in range(xs[0], xs[2] + 1, 240) for z in range(xs[1], xs[3] + 1, 240)]
    t1 = fl + ['#wait 30'] + chk + ['say PROBES_DONE']
    t2 = ['data get storage bt_place:s log', 'function bt_place:menu', 'save-all flush', '#wait 5', 'say SAVED', 'stop']
    for n, c in (('t0', t0), ('t1', t1), ('t2', t2)):
        open(os.path.join(WS, 'Editing', '11-2', n + '.txt'), 'w', encoding='utf8', newline='\n').write('\n'.join(c) + '\n')
    print('명령', len(t0), len(t1), len(t2), '확인칸', len(probes))
if step == 'read':
    L = open(os.path.join(SRV, 'out.log'), encoding='utf8', errors='replace').read().splitlines()
    ok = [l.split('PROBE_OK ')[1] for l in L if 'PROBE_OK ' in l]
    no = [l.split('PROBE_NO ')[1] for l in L if 'PROBE_NO ' in l]
    err = [l for l in L if re.search(r'ERROR|WARN.*(datapack|function|Failed|Couldn)|Unknown|Invalid|Exception', l)]
    rep = dict(확인됨=len(ok), 없음=len(no), 없음목록=no, 오류줄수=len(err), 오류줄=err[:40])
    json.dump(rep, open(os.path.join(Q, '서버시험.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps({k: v if not isinstance(v, list) else v[:15] for k, v in rep.items()}, ensure_ascii=False, indent=1))
