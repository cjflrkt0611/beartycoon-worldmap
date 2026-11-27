"""12-0 X4-A: 정본 설치 기록에서 천막 마굿간 중복 1건(먼저 놓은 y174 기록)과 '되돌리는 중' 칸(ucur, 끝난 되돌리기의 찌꺼기)을 지운다. 블록은 안 건드림."""
import gzip, os, sys, shutil, struct, subprocess
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b31_io as nbt
if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower():
    sys.exit('게임 켜짐')
p = os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\data\bt_place\command_storage.dat')
bk = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\백업\12-0\command_storage_전.dat'
if not os.path.exists(bk):
    shutil.copy2(p, bk)
n, r = nbt.parse(gzip.decompress(open(p, 'rb').read()))
s = r['data'][1]['contents'][1]['s'][1]
ty, (ety, log) = s['log']
I = lambda e, k: struct.unpack('>i', e[k][1])[0]
dup = [i for i, e in enumerate(log) if e['label'][1] == '천막 마굿간']
print('천막 마굿간 기록', [(i, I(log[i], 'y')) for i in dup])
assert len(dup) == 2 and I(log[dup[0]], 'y') == 174 and I(log[dup[1]], 'y') == 175
del log[dup[0]]
had = 'ucur' in s
s.pop('ucur', None)
open(p, 'wb').write(gzip.compress(nbt.serialize(n, r)))
n2, r2 = nbt.parse(gzip.decompress(open(p, 'rb').read()))
s2 = r2['data'][1]['contents'][1]['s'][1]
print('기록 수', len(s2['log'][1][1]), 'ucur 있었음', had, '지금', 'ucur' in s2, '다른 키 수', len(s2))
