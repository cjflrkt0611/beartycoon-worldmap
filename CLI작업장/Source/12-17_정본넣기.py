r"""12-17 정본에 넣기: 지형 오류 1단계(12-15) + M4 망루 2자리(12-14b) + 새 설치 도구(12-16).
python -I -X utf8 12-17_정본넣기.py [--실행]   (--실행 없으면 확인만)
- 정본은 백업 …_20261129_2222 와 data 파일이 같을 때만 진행(그 뒤 바뀌었으면 멈춤).
- 지형·망루는 12-5_정본얹기.py(청크 단위, 정본=기준일 때만 교체, 얹은 뒤 다시 읽어 셈)로.
- 망루 작업본의 entities(시험용 갑옷 거치대)·poi·다른 리전은 옮기지 않음.
- 설치 기록은 정본 저장소에 새 2건만 덧붙이고, 설치 번호 #n 만 새 기록의 u 최댓값으로.
- 보관 차원 undo14·undo15 는 망루 작업본 것으로 바꿈(교체 전 백업)."""
import os, sys, shutil, subprocess, gzip, struct, hashlib
ROOT = r'C:\Users\처리\Desktop\베어타이쿤 월드맵'
sys.path.insert(0, os.path.join(ROOT, 'CLI작업장', 'Source'))
import b31_io as io
RUN = '--실행' in sys.argv
J = os.path.join(os.environ['APPDATA'], '.minecraft', 'saves', 'BearTycoon_W07_건축배치')
BASE_NAME = 'BearTycoon_W07_건축배치_정본_20261129_2222'
B = os.path.join(ROOT, 'output', '월드정본', BASE_NAME)
W14 = os.path.join(ROOT, 'CLI작업장', '월드', '정본작업본_12-14b', 'world')
W15 = os.path.join(ROOT, 'CLI작업장', '월드', '정본작업본_12-15', 'region')
NEWPACK = os.path.join(ROOT, 'CLI작업장', 'Editing', '08-0_설치팩', 'bt_place')
BK = os.path.join(ROOT, 'CLI작업장', '백업', '12-17')
PACKBK = os.path.join(ROOT, 'output', '월드정본', '설치도구_교체전_20261130')
LOCK = os.path.join(ROOT, 'handoff', '교신', '세계잠금.md')
LINE = '| BearTycoon_W07_건축배치 | Max | 11/30 | 12-17 지형 1단계·M4 망루·설치 도구 넣기 |\n'
OV = os.path.join(ROOT, 'CLI작업장', 'Source', '12-5_정본얹기.py')
TOWER_NPZ = os.path.join(ROOT, 'CLI작업장', 'Editing', '12-14b', '얹기')

if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower():
    sys.exit('게임이 켜져 있습니다.')
for f in ('data/bt_place/command_storage.dat', 'data/minecraft/scoreboard.dat', 'level.dat'):
    if open(os.path.join(J, f), 'rb').read() != open(os.path.join(B, f), 'rb').read():
        sys.exit('정본이 백업 뒤로 바뀜: ' + f)
lock = open(LOCK, encoding='utf-8').read()
if 'BearTycoon_W07_건축배치 |' in lock.split('|---|')[-1]:
    sys.exit('세계잠금에 다른 줄이 있음')


def tree_hash(d):
    h = hashlib.sha256(); n = 0
    for r, ds, fs in os.walk(d):
        ds.sort()
        for f in sorted(fs):
            p = os.path.join(r, f); h.update(os.path.relpath(p, d).encode()); h.update(open(p, 'rb').read()); n += 1
    return n, h.hexdigest()


# ---- 설치 기록·점수 미리 만들기(확인 단계에서도 만들어 봄)
SP = os.path.join(J, 'data', 'bt_place', 'command_storage.dat')
raw = gzip.open(SP).read(); name, root = io.parse(raw)
assert io.serialize(name, root) == raw, '저장소 왕복 불일치'
wname, wroot = io.parse(gzip.open(os.path.join(W14, 'data', 'bt_place', 'command_storage.dat')).read())
L = root['data'][1]['contents'][1]['s'][1]['log'][1]; WL = wroot['data'][1]['contents'][1]['s'][1]['log'][1]
assert L[0] == 10 and WL[0] == 10 and len(L[1]) == 32 and len(WL[1]) == 34
assert all(io.serialize('', {'x': (10, a)}) == io.serialize('', {'x': (10, b)}) for a, b in zip(L[1], WL[1][:32])), '앞 기록 다름'
new = WL[1][32:]
us = [struct.unpack('>i', e['u'][1])[0] for e in new]; slots = [struct.unpack('>i', e['slot'][1])[0] for e in new]
print('새 기록', [(e['label'][1], s, u) for e, s, u in zip(new, slots, us)])
L[1].extend(new)
new_storage = gzip.compress(io.serialize(name, root))

SC = os.path.join(J, 'data', 'minecraft', 'scoreboard.dat')
sraw = gzip.open(SC).read(); sname, sroot = io.parse(sraw)
assert io.serialize(sname, sroot) == sraw, '점수판 왕복 불일치'
n_old = None
for e in sroot['data'][1]['PlayerScores'][1][1]:
    if e['Name'][1] == '#n' and e['Objective'][1] == 'bt_pt':
        n_old = struct.unpack('>i', e['Score'][1])[0]; e['Score'] = (3, struct.pack('>i', max(us)))
assert n_old is not None and max(us) > n_old, (n_old, us)
print('설치 번호 #n', n_old, '→', max(us))
new_score = gzip.compress(io.serialize(sname, sroot))

if not RUN:
    print('확인만 — 지형·망루 얹기 계획:')
    subprocess.run([sys.executable, '-I', '-X', 'utf8', OV, W15, os.path.join(ROOT, 'CLI작업장', 'Editing', '12-15'), '12-17_지형', '--기준', BASE_NAME])
    subprocess.run([sys.executable, '-I', '-X', 'utf8', OV, os.path.join(W14, 'dimensions', 'minecraft', 'overworld', 'region'), TOWER_NPZ, '12-17_망루', '--기준', BASE_NAME])
    sys.exit(0)

open(LOCK, 'a', encoding='utf-8').write(LINE)
try:
    os.makedirs(BK, exist_ok=True)
    for f in ('data/bt_place/command_storage.dat', 'data/minecraft/scoreboard.dat'):
        os.makedirs(os.path.dirname(os.path.join(BK, f)), exist_ok=True); shutil.copy2(os.path.join(J, f), os.path.join(BK, f))
    for u in ('undo14', 'undo15'):
        shutil.copytree(os.path.join(J, 'dimensions', 'bt_place', u), os.path.join(BK, 'dimensions', u))
    # 1) 지형 2) 망루
    for args in ([W15, os.path.join(ROOT, 'CLI작업장', 'Editing', '12-15'), '12-17_지형'],
                 [os.path.join(W14, 'dimensions', 'minecraft', 'overworld', 'region'), TOWER_NPZ, '12-17_망루']):
        r = subprocess.run([sys.executable, '-I', '-X', 'utf8', OV, *args, '--기준', BASE_NAME, '--실행'], capture_output=True, text=True, encoding='utf-8')
        print(r.stdout[-1500:], r.stderr[-800:])
        if r.returncode != 0:
            raise SystemExit('얹기 실패')
    # 3) 보관 차원
    for u in ('undo14', 'undo15'):
        dst = os.path.join(J, 'dimensions', 'bt_place', u)
        shutil.rmtree(dst); shutil.copytree(os.path.join(W14, 'dimensions', 'bt_place', u), dst)
        print(u, tree_hash(dst)[0], '파일', '같음' if tree_hash(dst) == tree_hash(os.path.join(W14, 'dimensions', 'bt_place', u)) else '다름!')
    # 4) 기록·점수
    open(SP, 'wb').write(new_storage); open(SC, 'wb').write(new_score)
    chk = io.parse(gzip.open(SP).read())[1]['data'][1]['contents'][1]['s'][1]['log'][1][1]
    print('설치 기록', len(chk))
    # 5) 설치 도구
    assert not os.path.exists(PACKBK)
    os.rename(os.path.join(J, 'datapacks', 'bt_place'), PACKBK)
    shutil.copytree(NEWPACK, os.path.join(J, 'datapacks', 'bt_place'))
    a, b = tree_hash(NEWPACK), tree_hash(os.path.join(J, 'datapacks', 'bt_place'))
    print('설치 도구', a[0], '같음' if a == b else '다름!', '옛 도구 →', PACKBK)
finally:
    t = open(LOCK, encoding='utf-8').read(); open(LOCK, 'w', encoding='utf-8').write(t.replace(LINE, ''))
print('끝')
