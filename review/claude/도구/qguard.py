"""실행기 큐 지킴이: 사용량 한도(429)로 큐가 연달아 실패하면 큐를 보류로 옮기고, 한도가 풀리면 되돌린다.
코드 0으로 끝났는데 <단계>_인계.md만 있고 보고가 없으면 이어서 하기 큐(<id>b)를 만든다."""
import os, re, sys, time, shutil, datetime as dt
WS = r"C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장"
Q, DONE, LOG, OUT = [os.path.join(WS, d) for d in ('큐', '완료', '로그', '산출물')]
HOLD = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hold')
LST = os.path.join(LOG, '_완료목록.txt')
def p(*a): print(dt.datetime.now().strftime('%H:%M:%S'), *a, flush=True)
def lines(): return [l.strip().lstrip('\ufeff') for l in open(LST, encoding='utf-8-sig') if l.strip()]
def reset_time(txt):
    m = re.search(r'resets (\d+)(?::(\d+))?\s*(am|pm)', txt)
    if not m: return dt.datetime.now() + dt.timedelta(minutes=30)
    h = int(m.group(1)) % 12 + (12 if m.group(3) == 'pm' else 0); mi = int(m.group(2) or 0)
    t = dt.datetime.now().replace(hour=h, minute=mi, second=0, microsecond=0)
    if t < dt.datetime.now() - dt.timedelta(minutes=5): t += dt.timedelta(days=1)
    return t
def hold_queue():
    for f in sorted(os.listdir(Q)):
        if '__' in f and f.endswith('.txt'): shutil.move(os.path.join(Q, f), os.path.join(HOLD, f)); p('보류로', f)
BS = chr(92)
def cont_job(jobname, stage):
    src = os.path.join(DONE, jobname); base = jobname.split('__')[0]
    dst = os.path.join(HOLD, base + 'b__cli.txt')
    if os.path.exists(dst) or not os.path.exists(src): return
    body = open(src, encoding='utf-8').read()
    head = (f"## 이어서 하기 (앞 실행이 사용량 한도로 멈춤)\n- 먼저 `산출물{BS}{stage}_인계.md`와 `산출물{BS}{stage}_진행.md`를 읽고, 거기 적힌 다음 할 일부터 끝까지 한다.\n"
            f"- 백업 `백업{BS}{stage}{BS}`은 이미 있다. 시작 확인은 작업장 리전이 그 백업과 같은지만 본다(인계에 '월드 쓰기 0'이면 같아야 한다. 이미 썼으면 저장 기록 해시와 같은지 본다). 적용은 늘 그 백업에서 다시 만든다.\n"
            f"- 아래 원래 지시를 모두 지킨다. 끝나면 원래 지시의 마지막 문장대로 말하고 멈춘다.\n\n---\n\n")
    open(dst, 'w', encoding='utf-8', newline='\n').write(head + body); p('이어서 하기 큐 만듦', os.path.basename(dst))
seen = len(lines()) if len(sys.argv) < 2 else int(sys.argv[1])
until = dt.datetime.strptime(sys.argv[2], '%Y-%m-%d %H:%M') if len(sys.argv) > 2 else None
p('시작, 완료목록 줄', seen, '보류 해제 시각', until)
end = dt.datetime.now() + dt.timedelta(hours=30)
while dt.datetime.now() < end:
    L = lines()
    for l in L[seen:]:
        m = re.match(r'(\S+) 종료 코드=(-?\d+)', l)
        if not m: continue
        jid, code = m.group(1), int(m.group(2)); job = jid + '__cli.txt'
        txt = open(os.path.join(LOG, jid + '.log'), encoding='utf-8', errors='replace').read() if os.path.exists(os.path.join(LOG, jid + '.log')) else ''
        stg = re.match(r'\d+b?_([0-9A-Za-z\-]+)', jid); stage = stg.group(1) if stg else ''
        if 'usage_limit_reached' in txt or "hit your" in txt.lower():
            hold_queue()
            if os.path.exists(os.path.join(DONE, job)): shutil.move(os.path.join(DONE, job), os.path.join(HOLD, job)); p('한도 실패 → 보류로', job)
            t = reset_time(txt) + dt.timedelta(minutes=3); until = max(until or t, t); p('보류 해제 예정', until)
        elif code == 0 and stage and os.path.exists(os.path.join(OUT, stage + '_인계.md')) and not os.path.exists(os.path.join(OUT, stage + '_보고.md')):
            cont_job(job, stage)
    seen = len(L)
    if until and dt.datetime.now() >= until and not any(os.listdir(Q)):
        for f in sorted(os.listdir(HOLD)):
            shutil.move(os.path.join(HOLD, f), os.path.join(Q, f)); p('큐로 되돌림', f)
        until = None
    if until is None and not os.listdir(HOLD) and L and L[-1].startswith('0039_') and ' 종료 코드=0 ' in L[-1] and not os.listdir(Q):
        p('0039 끝, 지킴이 종료'); break
    time.sleep(2)
