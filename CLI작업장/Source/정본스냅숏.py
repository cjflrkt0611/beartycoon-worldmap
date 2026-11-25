"""정본 세계 스냅숏: 세계 폴더를 output/월드정본/<이름>_<날짜시각>/ 으로 통째 복사하고 파일별 SHA256 목록을 남긴다.

python -I -X utf8 정본스냅숏.py <세계 폴더> <이름>
- 게임(javaw)이 켜져 있으면 멈춘다(복사 도중 게임이 쓰면 깨진 사본이 됨).
- session.lock 은 복사하지 않는다.
- 복사 뒤 원본·사본 해시를 다시 비교해 다르면 실패로 끝낸다.
"""
import hashlib, os, shutil, subprocess, sys, time

src, name = sys.argv[1], sys.argv[2]
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower():
    sys.exit('게임이 켜져 있습니다. 닫은 뒤 다시 실행하세요.')
dst = os.path.join(ROOT, 'output', '월드정본', f'{name}_{time.strftime("%Y%m%d_%H%M")}')
os.makedirs(os.path.dirname(dst), exist_ok=True)
shutil.copytree(src, dst, ignore=shutil.ignore_patterns('session.lock'))


def h(p):
    d = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            d.update(b)
    return d.hexdigest()


lines, bad, total = [], 0, 0
for dp, dn, fn in os.walk(dst):
    dn.sort()
    for f in sorted(fn):
        p = os.path.join(dp, f)
        rel = os.path.relpath(p, dst)
        a = h(p)
        total += os.path.getsize(p)
        if a != h(os.path.join(src, rel)):
            bad += 1
        lines.append(f'{a}  {rel}')
with open(dst + '_해시.txt', 'w', encoding='utf-8') as f:
    f.write(f'# 원본 {src}\n# 사본 {dst}\n# 파일 {len(lines)}개, {total/2**20:.0f}MB, 원본과 다른 파일 {bad}\n' + '\n'.join(lines) + '\n')
print(dst, len(lines), f'{total/2**20:.0f}MB', '다름', bad)
sys.exit(1 if bad else 0)
