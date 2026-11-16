"""취합본 세계가 닫히면 지정 리전들을 넣는다: python put_when_closed.py <snapdir> r.9.3 ..."""
import os, sys, time, shutil, hashlib, msvcrt
D = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(os.environ['APPDATA'], '.minecraft', 'saves', 'BearTycoon_W07_취합본_검토')
R = os.path.join(W, 'dimensions', 'minecraft', 'overworld', 'region')
snap = os.path.join(D, sys.argv[1]); regs = sys.argv[2:]
def closed():
    try:
        f = open(os.path.join(W, 'session.lock'), 'r+b'); msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1); msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1); f.close(); return True
    except Exception:
        return False
for _ in range(2880):  # 최대 12시간
    if closed(): break
    time.sleep(15)
else:
    print('시간 초과'); sys.exit(1)
time.sleep(5)
h = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
for r in regs:
    shutil.copy2(os.path.join(R, r + '.mca'), os.path.join(D, 'saves_old', f'{r}.before_{sys.argv[1]}.mca'))
    shutil.copy2(os.path.join(snap, r + '.mca'), os.path.join(R, r + '.mca'))
    print(time.strftime('%H:%M:%S'), r, '넣음', h(os.path.join(R, r + '.mca')) == h(os.path.join(snap, r + '.mca')))
