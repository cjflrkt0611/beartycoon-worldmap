"""정본 세계와 정본 사본 해시 목록을 대조한다.
python -I -X utf8 정본대조.py <세계 폴더> <해시.txt>
출력: 바뀐·새·없어진 파일 수와 목록(앞 30개). region/entities 의 바뀐 파일은 게임을 열기만 해도 생길 수 있다(청크 저장).
"""
import hashlib, os, sys
src, hf = sys.argv[1], sys.argv[2]
want = {}
for line in open(hf, encoding='utf-8'):
    if line.startswith('#') or not line.strip():
        continue
    h, rel = line.rstrip('\n').split('  ', 1)
    want[rel] = h


def h(p):
    d = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            d.update(b)
    return d.hexdigest()


have = {}
for dp, dn, fn in os.walk(src):
    for f in fn:
        if f == 'session.lock':
            continue
        p = os.path.join(dp, f)
        have[os.path.relpath(p, src)] = p
ch = [r for r in have if r in want and h(have[r]) != want[r]]
new = [r for r in have if r not in want]
gone = [r for r in want if r not in have]
print('바뀜', len(ch), '새', len(new), '없어짐', len(gone))
for r in (ch + new + gone)[:30]:
    print(' ', r)
