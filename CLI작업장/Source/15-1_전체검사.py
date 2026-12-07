"""15-1 맵 전체 오류 검사(읽기만). 리전 r.0..11 × r.0..11 을 타일(256×256 + 둘레 16)로 나눠 scan151.work 를 일꾼 3개로 돌린다.
쓰기: python -I -X utf8 15-1_전체검사.py <태그> [리전폴더] [--시험]
결과: Editing/15-1/전체_<태그>/t_<x>_<z>.npz(열 지도), t_<x>_<z>.json(E1 E2 E3 E9), 진행 산출물/15-1_진행.md. 이어하기 됨."""
import os, sys, json, time, pathlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import scan151
ROOT = pathlib.Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵')
WS = ROOT/'CLI작업장'
AR = pathlib.Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치'))/'dimensions/minecraft/overworld/region'
BIOJ = str(WS/'Editing/05-0A_바이옴정보.json')
PROG = WS/'산출물/15-1_진행.md'

def prog(line, top=None):
    old = PROG.read_text(encoding='utf8').splitlines() if PROG.exists() else ['진행: 0/0']
    if top: old[0] = top
    PROG.write_text('\n'.join(old+([time.strftime('- %m-%d %H:%M ')+line] if line else []))+'\n', encoding='utf8')

def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]; tag = a[0]; rd = a[1] if len(a) > 1 else str(AR)
    OUT = WS/f'Editing/15-1/전체_{tag}'; OUT.mkdir(parents=True, exist_ok=True)
    tiles = [(rx*512+qx*256, rz*512+qz*256) for rx in range(12) for rz in range(12) for qx in (0, 1) for qz in (0, 1)]
    tiles = [t for t in tiles if t[0] < 6000 and t[1] < 6000]
    if '--시험' in sys.argv: tiles = [(2560, 1792), (2560, 2048)]
    todo = [t for t in tiles if not (OUT/f't_{t[0]}_{t[1]}.json').exists()]
    prog(f'전체검사 {tag} 시작: 타일 {len(tiles)}개 중 남은 {len(todo)}', top=f'진행: {len(tiles)-len(todo)}/{len(tiles)}')
    from multiprocessing import Pool
    t0 = time.time(); done = len(tiles)-len(todo)
    with Pool(3) as pool:
        for res, maps in pool.imap_unordered(scan151.work, [(rd, BIOJ, tx, tz, 256, 16) for tx, tz in todo]):
            tx, tz = res['tile']
            if maps is not None: np.savez_compressed(OUT/f't_{tx}_{tz}.npz', **maps)
            json.dump(res, open(OUT/f't_{tx}_{tz}.json', 'w', encoding='utf8'), ensure_ascii=False)
            done += 1
            if done % 8 == 0 or done == len(tiles):
                el = time.time()-t0; left = el/max(1, done-(len(tiles)-len(todo)))*(len(tiles)-done)
                prog(f'타일 {done}/{len(tiles)} ({el/60:.0f}분, 남은 어림 {left/60:.0f}분)', top=f'진행: {done}/{len(tiles)}')
            print(tx, tz, 'E1', len(res.get('E1', [])), 'E2', len(res.get('E2', [])), 'E3', len(res.get('E3', [])), 'E9', res.get('E9'), flush=True)
    prog(f'전체검사 {tag} 끝 ({(time.time()-t0)/60:.0f}분)', top=f'진행: {len(tiles)}/{len(tiles)}')

if __name__ == '__main__':
    main()
