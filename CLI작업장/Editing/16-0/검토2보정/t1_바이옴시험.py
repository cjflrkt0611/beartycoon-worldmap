"""apply_만바이옴.py 쓰기를 사본 리전에서 시험(정본 읽기만). python -I -X utf8 t1_바이옴시험.py <사본 폴더>
사본에 정본 리전 3개 복사 → apply_만바이옴.py 쓰기 --시험 → 사본과 정본을 청크마다 비교: 블록 같음, 바이옴은 목록 칸만 '후'로 다름."""
import sys, json, shutil, subprocess
from pathlib import Path
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토2보정')
import numpy as np, c0
from c0 import io, L, HERE
T = Path(sys.argv[1]); T.mkdir(parents=True, exist_ok=True)
cells = json.load(open(HERE/'바이옴칸_만바이옴.json', encoding='utf8'))['칸']
regs = sorted({(c['x'] >> 9, c['z'] >> 9) for c in cells})
for a, b in regs: shutil.copy2(L.AR/f'r.{a}.{b}.mca', T/f'r.{a}.{b}.mca')
r = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(HERE/'apply_만바이옴.py'), '쓰기', '--시험', str(T)], capture_output=True, text=True, encoding='utf8')
print(r.stdout[-600:], r.stderr[-600:])
want = {}
for c in cells: want[(c['x'] >> 2, c['y'] >> 2, c['z'] >> 2)] = c['후']
blk_diff = bio_diff = bio_ok = bio_other = chunks = 0
for a, b in regs:
    r0 = (L.AR/f'r.{a}.{b}.mca').read_bytes(); r1 = (T/f'r.{a}.{b}.mca').read_bytes()
    for i in range(1024):
        p0, p1 = io.payload(r0, i), io.payload(r1, i)
        if p0 is None: continue
        if p0 == p1: continue
        chunks += 1
        t0, t1 = io.parse(p0)[1], io.parse(p1)[1]
        if (io.chunk_volume(t0) != io.chunk_volume(t1)).any(): blk_diff += 1
        b0, b1 = io.chunk_biomes(t0), io.chunk_biomes(t1)
        cx, cz = a*32+i % 32, b*32+i//32
        for s_, k_ in zip(*np.nonzero(b0 != b1)):
            y4 = s_*4-16+(k_ >> 4); z4 = cz*4+((k_ >> 2) & 3); x4 = cx*4+(k_ & 3)
            key = (x4, y4, z4); bio_diff += 1
            if want.get(key) == io.BIO.names[int(b1[s_, k_])]: bio_ok += 1
            else: bio_other += 1
        # 목록 칸이 이 청크에 있는데 안 바뀐 것
out = dict(바뀐청크=chunks, 블록다른청크=blk_diff, 바이옴다른칸=bio_diff, 목록대로=bio_ok, 목록밖바뀜=bio_other, 목록칸수=len(cells))
print(out); json.dump(out, open(HERE/'시험_만바이옴_대조.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
