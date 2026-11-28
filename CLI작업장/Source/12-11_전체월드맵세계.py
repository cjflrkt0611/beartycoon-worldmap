r"""12-11 전체 월드맵 둘러보기 세계: 최신 정본 백업을 통째 복사하고 세계 이름만 바꾼다(정본은 읽지도 쓰지도 않음).
python -I -X utf8 Source/12-11_전체월드맵세계.py <정본 백업 폴더> <만들 폴더> <세계 제목>"""
import gzip, hashlib, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b31_io as nbt
src, dst, title = sys.argv[1:4]
if os.path.exists(dst):
    sys.exit('이미 있음: ' + dst)
shutil.copytree(src, dst, ignore=shutil.ignore_patterns('session.lock', 'level.dat_old'))
p = os.path.join(dst, 'level.dat')
n, r = nbt.parse(gzip.decompress(open(p, 'rb').read()))
d = r['Data'][1]
print('전 이름', d['LevelName'][1], '게임 모드', d.get('GameType'), '명령 허용', d.get('allowCommands'))
d['LevelName'] = (8, title)
open(p, 'wb').write(gzip.compress(nbt.serialize(n, r)))
n2, r2 = nbt.parse(gzip.decompress(open(p, 'rb').read()))
print('후 이름', r2['Data'][1]['LevelName'][1])
h = lambda f: hashlib.sha256(open(f, 'rb').read()).hexdigest()
tot = bad = 0
for dp, _, fs in os.walk(src):
    for f in fs:
        if f in ('session.lock', 'level.dat', 'level.dat_old'):
            continue
        a = os.path.join(dp, f); b = os.path.join(dst, os.path.relpath(a, src)); tot += 1
        bad += (not os.path.exists(b)) or h(a) != h(b)
print('파일', tot, '다름', bad)
