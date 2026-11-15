import gzip, os, shutil, sys, hashlib, json
B = os.path.join(os.path.expanduser('~'), 'Desktop', '베어타이쿤 월드맵'); C = os.path.join(B, 'CLI작업장')
sys.path.insert(0, os.path.join(C, 'Source'))
import b31_io as io
D = os.path.dirname(os.path.abspath(__file__))
src = os.path.join(C, '월드', 'BearTycoon_W07_6000')
dst = os.path.join(os.environ['APPDATA'], '.minecraft', 'saves', 'BearTycoon_W07_05-0A_바이옴시험_검토')
assert not os.path.exists(dst), dst
h = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
def walk(root):
    out = {}
    for dp, _, fs in os.walk(root):
        for f in fs:
            if f == 'session.lock': continue
            p = os.path.join(dp, f); out[os.path.relpath(p, root).replace('\\', '/')] = h(p)
    return out
before = walk(src)
json.dump(before, open(os.path.join(D, 'w5_src_hash.json'), 'w'))
shutil.copytree(src, dst, ignore=shutil.ignore_patterns('session.lock'))
after = walk(dst)
bad = [k for k, v in before.items() if k != 'level.dat' and after.get(k) != v]
lv = os.path.join(dst, 'level.dat')
name, root = io.parse(gzip.decompress(open(lv, 'rb').read()))
root['Data'][1]['LevelName'] = (8, 'BearTycoon 05-0A 바이옴·지면 시험 검토 (B1+B2+B3+04-1B+05-0A)')
open(lv, 'wb').write(gzip.compress(io.serialize(name, root)))
print('파일', len(before), 'LevelName', io.parse(gzip.decompress(open(lv, 'rb').read()))[1]['Data'][1]['LevelName'][1])
print('불일치', bad)
