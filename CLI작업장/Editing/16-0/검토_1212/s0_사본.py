# 정본 리전을 읽어 스크래치에 사본(세계는 읽기만). 읽는 동안 파일이 바뀌면 다시 읽음.
from lib import *
import os
regs = sorted({p.name for t in JOBS for p in bk(t).glob('*.mca')}); SNAP.mkdir(parents=True, exist_ok=True); R = {}
for r in regs:
    for _ in range(5):
        a = os.stat(L.AR/r); raw = (L.AR/r).read_bytes(); raw2 = (L.AR/r).read_bytes(); b = os.stat(L.AR/r)
        if a.st_mtime_ns == b.st_mtime_ns and raw == raw2: break
        time.sleep(1)
    else: print('계속 바뀜', r)
    bad = 0
    for i in range(1024):
        try: io.payload(raw, i)
        except Exception as e: bad += 1
    (SNAP/r).write_bytes(raw); R[r] = [time.strftime('%m-%d %H:%M:%S', time.localtime(b.st_mtime)), len(raw), '깨진청크', bad]; print(r, R[r])
(SNAP/'command_storage.dat').write_bytes((L.AW/'data/bt_place/command_storage.dat').read_bytes())
json.dump(dict(읽은시각=time.strftime('%m-%d %H:%M:%S'), 리전=R), open(HERE/'s0_사본.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
