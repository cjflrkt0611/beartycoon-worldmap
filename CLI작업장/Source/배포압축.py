"""정본 세계를 배포용 zip으로 묶는다(정본은 읽기만).
python -I -X utf8 배포압축.py <세계 폴더> <출력 zip> <zip 안 폴더 이름>
- 게임(javaw)이 켜져 있으면 멈춘다.
- 빼는 것: session.lock, 플레이어 개인 기록(players/·ec_player_profiles/·modplayerdata/·essentialcommands/·playerdata/·stats/·advancements/)
- 끝에 zip을 다시 열어 파일 수·CRC 검사(testzip)를 하고 SHA256을 출력한다.
"""
import hashlib, os, subprocess, sys, zipfile

src, out, top = sys.argv[1], sys.argv[2], sys.argv[3]
if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower():
    sys.exit('게임이 켜져 있습니다. 닫은 뒤 다시 실행하세요.')
SKIP_DIRS = {'players', 'ec_player_profiles', 'modplayerdata', 'essentialcommands', 'playerdata', 'stats', 'advancements'}
n = 0
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for dp, dn, fn in os.walk(src):
        rel = os.path.relpath(dp, src)
        if rel == '.':
            dn[:] = [d for d in dn if d not in SKIP_DIRS]
        for f in fn:
            if f == 'session.lock':
                continue
            p = os.path.join(dp, f)
            z.write(p, os.path.join(top, os.path.relpath(p, src)).replace('\\', '/'))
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
