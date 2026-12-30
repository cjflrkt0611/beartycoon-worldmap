"""정본 세계를 배포용 zip으로 묶는다(정본은 읽기만).
python -I -X utf8 배포압축.py <세계 폴더> <출력 zip> <zip 안 폴더 이름>
- 게임(javaw)이 켜져 있으면 멈춘다.
- 빼는 것: session.lock, 플레이어 개인 기록(players/·ec_player_profiles/·modplayerdata/·essentialcommands/·playerdata/·stats/·advancements/)
- 12/15부터 같이 빼는 것: 제작자 검수용 팩 bt_tour16, 건축물 설치 도구 bt_place(데이터팩·저장소·되돌리기 차원, 사용자 12/15), 두 팩의 점수판과 제작자 점수(배포사본손질.py)
- 12/26부터: 떨어진 아이템의 '던진 사람'(Thrower)에 남은 제작자 계정 번호도 사본에서 지움
- 12/31부터: 시범 NPC(bt_npc 데이터팩, 세계 안 리소스팩, 'bt_npc' 꼬리표가 붙은 사람·소품)를 뺌. 서버의 NPC는 RPG팀이 따로 세움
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
sys.path.insert(0, HERE)
import b31_io as io, uuid, zlib
_pd = os.path.join(src, 'players', 'data')
OWN = [uuid.UUID(f[:-4]).bytes for f in (os.listdir(_pd) if os.path.isdir(_pd) else []) if f.endswith('.dat')]
def throwless(p):
    """엔티티 리전에서 제작자가 던진 아이템의 Thrower 칸을 뺀 바이트. 고칠 것이 없으면 None"""
    b = bytearray(open(p, 'rb').read()); hit = 0
    if len(b) < 8192: return None
    for i in range(1024):
        o, cnt = int.from_bytes(b[4*i:4*i+3], 'big')*4096, b[4*i+3]
        if not o: continue
        ln = int.from_bytes(b[o:o+4], 'big')
        if b[o+4] != 2: continue
        d = zlib.decompress(b[o+5:o+4+ln])
        if b'bt_npc' not in d and not any(u in d for u in OWN): continue
        name, root = io.parse(d); k = len(root['Entities'][1][1])
        if b'bt_npc' in d:
            et, a = root['Entities'][1]; a = [e for e in a if 'bt_npc' not in (e['Tags'][1][1] if 'Tags' in e else ())]; root['Entities'] = (9, (et if a else 0, a)); hit += k-len(a)
        for e in root['Entities'][1][1]:
            if 'Thrower' in e and any(u in io.serialize('', {'Thrower': e['Thrower']}) for u in OWN): del e['Thrower']; hit += 1
        c = zlib.compress(io.serialize(name, root), 9); assert len(c)+5 <= cnt*4096, p
        b[o:o+cnt*4096] = ((len(c)+1).to_bytes(4, 'big')+b'\x02'+c).ljust(cnt*4096, b'\0')
    if hit: print('던진 사람·시범 NPC 지움', os.path.basename(p), hit)
    return bytes(b) if hit else None
n = 0
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for dp, dn, fn in os.walk(src):
        rel = os.path.relpath(dp, src)
        if rel == '.':
            dn[:] = [d for d in dn if d not in SKIP_DIRS and d != 'resourcepacks']
        relp = rel.replace('\\', '/')
        if relp == 'datapacks':
            dn[:] = [d for d in dn if d not in ('bt_tour16', 'bt_place', 'bt_npc')]
        if relp in ('data', 'dimensions'):
            dn[:] = [d for d in dn if d != 'bt_place']
        for f in fn:
            if f == 'session.lock':
                continue
            p = os.path.join(dp, f)
            if rel == '.' and f in ('level.dat', 'level.dat_old'):  # 계정 UUID(singleplayer_uuid) 등 개인 정보 뺀 사본으로
                tmp = os.path.join(tempfile.mkdtemp(), f)
                shutil.copy2(p, tmp)
                subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(os.path.dirname(os.path.abspath(__file__)), '레벨개인정보빼기.py'), tmp], check=True)
                fix(tmp, 'level')
                p = tmp
            elif f == 'scoreboard.dat':
                tmp = os.path.join(tempfile.mkdtemp(), f)
                shutil.copy2(p, tmp)
                fix(tmp, 'scoreboard')
                p = tmp
            if relp.endswith('/entities') and f.endswith('.mca'):
                q = throwless(p)
                if q:
                    tmp = os.path.join(tempfile.mkdtemp(), f)
                    open(tmp, 'wb').write(q); p = tmp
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
