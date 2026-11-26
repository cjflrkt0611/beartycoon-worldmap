"""out.log에서 정규식이 (이미 있던 것 n개를 넘어) 새로 나올 때까지 기다림. 인자: 정규식 [최소개수] [제한초]"""
import re, sys, time
LOG = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\09-3d\srv\out.log'
pat = re.compile(sys.argv[1]); need = int(sys.argv[2]) if len(sys.argv) > 2 else 1; lim = float(sys.argv[3]) if len(sys.argv) > 3 else 300
t0 = time.time()
while True:
    try: L = open(LOG, encoding='utf8', errors='replace').read().splitlines()
    except FileNotFoundError: L = []
    hits = [l for l in L if pat.search(l)]
    if len(hits) >= need:
        print(f'OK {time.time()-t0:.1f}s'); [print(h[:600]) for h in hits[-5:]]; break
    if time.time() - t0 > lim:
        print('TIMEOUT'); [print(l[:300]) for l in L[-15:]]; break
    time.sleep(0.5)
