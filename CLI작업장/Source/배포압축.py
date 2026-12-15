"""정본 세계를 배포용 zip으로 묶는다(정본은 읽기만).
python -I -X utf8 배포압축.py <세계 폴더> <출력 zip> <zip 안 폴더 이름>
- 게임(javaw)이 켜져 있으면 멈춘다.
- 빼는 것: session.lock, 플레이어 개인 기록(players/·ec_player_profiles/·modplayerdata/·essentialcommands/·playerdata/·stats/·advancements/)
- 12/15부터 같이 빼는 것: 제작자 검수용 팩 bt_tour16, 되돌리기 보관 차원(dimensions/bt_place)의 .mca, 제작자 점수(배포사본손질.py)
- 끝에 zip을 다시 열어 파일 수·CRC 검사(testzip)를 하고 SHA256을 출력한다.
"""
import hashlib, os, shutil, subprocess, sys, tempfile, zipfile

src, out, top = sys.argv[1], sys.argv[2], sys.argv[3]
if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower():
    sys.exit('게임이 켜져 있습니다. 닫은 뒤 다시 실행하세요.')
SKIP_DIRS = {'players', 'ec_player_profiles', 'modplayerdata', 'essentialcommands', 'playerdata', 'stats', 'advancements'}
HERE = os.path.dirname(os.path.abspath(__file__))
def fix(p, kind):
    subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(HERE, '배포사본손질.py'), kind, p], check=True)
n = 0
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for dp, dn, fn in os.walk(src):
        rel = os.path.relpath(dp, src)
        if rel == '.':
            dn[:] = [d for d in dn if d not in SKIP_DIRS]
        relp = rel.replace('\\', '/')
        if relp == 'datapacks':
            dn[:] = [d for d in dn if d != 'bt_tour16']
        for f in fn:
            if f == 'session.lock' or (relp.startswith('dimensions/bt_place') and f.endswith('.mca')):
                continue
            p = os.path.join(dp, f)
            if rel == '.' and f in ('level.dat', 'level.dat_old'):  # 계정 UUID(singleplayer_uuid) 등 개인 정보 뺀 사본으로
                tmp = os.path.join(tempfile.mkdtemp(), f)
                shutil.copy2(p, tmp)
                subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(os.path.dirname(os.path.abspath(__file__)), '레벨개인정보빼기.py'), tmp], check=True)
                fix(tmp, 'level')
                p = tmp
            elif (relp, f) == ('data/bt_place', 'command_storage.dat') or f == 'scoreboard.dat':
                tmp = os.path.join(tempfile.mkdtemp(), f)
                shutil.copy2(p, tmp)
                fix(tmp, 'storage' if f == 'command_storage.dat' else 'scoreboard')
                p = tmp
            z.write(p, os.path.join(top, os.path.relpath(os.path.join(dp, f), src)).replace('\\', '/'))
            n += 1
with zipfile.ZipFile(out) as z:
    bad = z.testzip()
    cnt = len(z.namelist())
h = hashlib.sha256()
with open(out, 'rb') as f:
    for b in iter(lambda: f.read(1 << 20), b''):
        h.update(b)
print(f'파일 {n} / zip 안 {cnt} / 깨진 파일 {bad} / {os.path.getsize(out)/2**20:.0f}MB / SHA256 {h.hexdigest()}')
sys.exit(1 if bad or cnt != n else 0)
