"""09-4c: 서버 로그 세기 + 원본 세계 해시 다시 대조(쓰기 0 확인). 실행: python -I -X utf8 logcheck.py"""
import re, json, os, hashlib
from pathlib import Path
HERE = Path(__file__).resolve().parent; QA = HERE.parents[1]/'QA/09-4c'
log = (HERE/'srv/out.log').read_text(encoding='utf8', errors='replace').splitlines()
pat = re.compile(r"error|exception|corrupt|couldn't load|failed to|unexpected error", re.I)
errs = [(i + 1, l) for i, l in enumerate(log) if pat.search(l)]
warn = [(i + 1, l) for i, l in enumerate(log) if '/WARN]' in l and 'Missing data pack' not in l and 'OFFLINE' not in l
        and 'authenticate usernames' not in l and 'any username they choose' not in l and 'online-mode' not in l]
notl = [l for l in log if 'NOTLOADED' in l]
q = [int(m.group(1)) for l in log for m in [re.search(r'(\d+) force loaded chunks? (?:were|was) found', l)] if m]
starts = sum('BATCH' in l and 'START' in l for l in log); ends = sum('BATCH' in l and 'END' in l for l in log)
done = [l for l in log if 'Done (' in l]
first_cmd = next((i for i, l in enumerate(log) if 'BATCH 0 START' in l), None); done_i = next((i for i, l in enumerate(log) if 'Done (' in l), None)
saved = [l for l in log if 'Saved the game' in l or 'save' in l.lower() and 'flush' in l.lower()]
stopped = any('Stopping server' in l for l in log)
# 원본 해시
W = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치'))
prep = json.load(open(QA/'서버_준비.json', encoding='utf8'))
now = {}
for n in prep['원본해시_전']:
    p = W/'level.dat' if n == 'level.dat' else W/'dimensions/minecraft/overworld/region'/n
    now[n] = hashlib.sha1(p.read_bytes()).hexdigest()
same = {n: now[n] == prep['원본해시_전'][n] for n in now}
r = dict(로그줄=len(log), Done줄=done, 명령이Done뒤=(first_cmd is not None and done_i is not None and first_cmd > done_i), 묶음시작=starts, 묶음끝=ends,
         forceload_query합=sum(q), forceload_query묶음=len(q), 안읽힌청크=len(notl), 안읽힌예=notl[:20], 오류줄수=len(errs), 오류줄=errs[:50],
         기타경고줄수=len(warn), 기타경고=warn[:30], 저장줄=saved[:5], 정상종료=stopped, 원본해시같음=same)
json.dump(r, open(QA/'서버_로그검사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print({k: v for k, v in r.items() if k not in ('오류줄', '기타경고', '안읽힌예')})
print('오류', errs[:10]); print('경고', warn[:10])
