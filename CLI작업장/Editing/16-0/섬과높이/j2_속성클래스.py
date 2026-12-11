# 26.2 jar 안에서 환경 속성(cloud_height) 정의 클래스를 찾고, 그 클래스의 상수 문자열을 보인다(읽기만).
import zipfile, os, re, struct
J = os.path.expandvars(r'%APPDATA%\.minecraft\versions\26.2\26.2.jar')
z = zipfile.ZipFile(J)
names = z.namelist()
print(z.read('data/minecraft/timeline/day.json').decode('utf8')[:2500])
hits = []
for n in names:
    if n.endswith('.class'):
        b = z.read(n)
        if b'cloud_height' in b or b'CLOUD_HEIGHT' in b: hits.append(n)
print('cloud_height 이 든 클래스', hits)
def strings(b):
    # 상수 풀의 UTF8 항목만 뽑는다
    out = []; p = 10; n = struct.unpack('>H', b[8:10])[0]; i = 1
    while i < n:
        t = b[p]
        if t == 1:
            L = struct.unpack('>H', b[p+1:p+3])[0]; out.append(b[p+3:p+3+L].decode('utf8', 'replace')); p += 3+L
        elif t in (7, 8, 16, 19, 20): p += 3
        elif t in (15,): p += 4
        elif t in (3, 4, 9, 10, 11, 12, 17, 18): p += 5
        elif t in (5, 6): p += 9; i += 1
        else: raise ValueError(t)
        i += 1
    return out
for n in hits:
    s = strings(z.read(n))
    print('==', n, len(s))
    print([x for x in s if len(x) < 90][:400])
for n in names:
    if 'attribute' in n.lower() and n.endswith('.class') and 'world/attribute' in n:
        print('속성 클래스', n)
