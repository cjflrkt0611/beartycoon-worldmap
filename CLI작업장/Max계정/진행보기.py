"""자동실행기 진행 보기: 지금 돌고 있는 큐 작업의 진행률·예상 종료·최근 동작을 10초마다 보여 준다.

읽기만 한다(로그·산출물). 종료: Ctrl+C
진행률은 다음 순서로 잡는다.
  1) 산출물\\<단계>_진행.md 안의 "진행: n/N" 줄 (실행자 규칙으로 적게 함)
  2) 같은 파일의 "## 상태" 표에서 끝난 줄 / 전체 줄
  3) 하위 작업(병렬 에이전트) 끝난 수 / 시작한 수
예상 종료 = 시작 + 경과 ÷ 진행률 (대략값. 마지막 합치기 단계가 길면 늦어질 수 있음)
"""
import json
import os
import re
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
LOG = WS / "로그"
OUT = WS / "산출물"
REFRESH = 10
DONE_WORDS = re.compile(r"끝|완료|done|✔|✅|통과")
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


class LogState:
    """로그 파일을 이어 읽으며 숫자를 모은다(파일이 바뀌면 처음부터)."""

    def __init__(self, path):
        self.path, self.pos = path, 0
        self.tools = 0
        self.out_tokens = 0
        self.denied = 0
        self.tasks = {}          # task_id -> 설명
        self.running = set()
        self.recent = []         # (보인 시각, 글)
        self.files_read = set()
        self.last_text = ""
        self.limit = None        # rate_limit_info
        self.result = None

    def note(self, s, seen):
        self.recent.append((seen, s))
        self.recent = self.recent[-8:]

    def update(self, first_pass):
        try:
            size = self.path.stat().st_size
        except OSError:
            return
        if size < self.pos:
            self.__init__(self.path)
        with self.path.open("rb") as f:
            f.seek(self.pos)
            data = f.read()
        cut = data.rfind(b"\n")
        if cut < 0:
            return
        self.pos += cut + 1
        seen = "" if first_pass else datetime.now().strftime("%H:%M:%S")
        for raw in data[: cut + 1].splitlines():
            try:
                d = json.loads(raw.decode("utf-8-sig", errors="replace"))
            except ValueError:
                continue
            t, st = d.get("type"), d.get("subtype")
            if t == "assistant":
                msg = d.get("message") or {}
                self.out_tokens += (msg.get("usage") or {}).get("output_tokens", 0) or 0
                for b in msg.get("content") or []:
                    if b.get("type") == "tool_use":
                        self.tools += 1
                        inp = b.get("input") or {}
                        what = inp.get("description") or inp.get("file_path") or inp.get("command") or inp.get("pattern") or ""
                        self.note(f"{b.get('name')}: {str(what)[:90]}", seen)
                    elif b.get("type") == "text" and b.get("text", "").strip():
                        self.last_text = b["text"].strip().replace("\n", " ")[:160]
            elif t == "system" and st == "task_started":
                self.tasks[d.get("task_id")] = d.get("description", "")
                self.running.add(d.get("task_id"))
                self.note(f"하위 작업 시작: {d.get('description', '')}", seen)
            elif t == "system" and st == "task_progress":
                desc = d.get("description", "")
                m = re.match(r"Reading (.+)$", desc)
                if m:
                    self.files_read.add(m.group(1))
                name = self.tasks.get(d.get("task_id"), "")
                self.note(f"  └ {name[:24]}: {desc[:70]}", seen)
            elif t == "system" and st == "background_tasks_changed":
                self.running = {x.get("task_id") for x in d.get("tasks") or []}
            elif t == "system" and st in ("task_completed", "task_notification", "task_finished"):
                self.running.discard(d.get("task_id"))
            elif t == "system" and st == "permission_denied":
                self.denied += 1
            elif t == "rate_limit_event":
                self.limit = d.get("rate_limit_info")
            elif t == "result":
                self.result = d


def read_status():
    try:
        return (LOG / "_상태.txt").read_text(encoding="utf-8-sig").strip()
    except OSError:
        return "(상태 파일 없음)"


def job_from_status(s):
    m = re.match(r"실행 중 (\S+) \((\S+)\) (\d{2}:\d{2}:\d{2})", s)
    if not m:
        return None
    job, kind, hms = m.groups()
    now = datetime.now()
    start = datetime.combine(now.date(), datetime.strptime(hms, "%H:%M:%S").time())
    if start > now + timedelta(minutes=1):
        start -= timedelta(days=1)
    return job, kind, start


def stage_progress(job):
    """산출물의 진행 파일에서 (끝난 수, 전체, 출처) 를 찾는다."""
    name = job.split("_", 1)[1] if "_" in job else job
    m = re.match(r"(\d+-\d+[A-Za-z0-9]*)", name)
    stage = m.group(1) if m else name
    f = OUT / f"{stage}_진행.md"
    if not f.exists():
        return None, f
    text = f.read_text(encoding="utf-8-sig", errors="replace")
    m = re.search(r"진행\s*[:：]\s*(\d+)\s*/\s*(\d+)", text)
    if m:
        return (int(m.group(1)), int(m.group(2)), "진행 줄"), f
    sec = re.split(r"^##\s*상태\s*$", text, flags=re.M)
    if len(sec) > 1:
        rows = [r for r in sec[1].splitlines() if r.startswith("|") and not re.match(r"^\|\s*-", r)][1:]
        rows = [r for r in rows if r.count("|") >= 3]
        if rows:
            done = sum(1 for r in rows if DONE_WORDS.search(r.split("|")[-2]))
            return (done, len(rows), "상태 표"), f
    return None, f


def bar(frac, width=28):
    n = int(round(frac * width))
    return "█" * n + "░" * (width - n)


def fmt_dur(sec):
    sec = int(max(sec, 0))
    h, r = divmod(sec, 3600)
    return f"{h}시간 {r // 60}분" if h else f"{r // 60}분"


def queue_waiting():
    try:
        return sorted(p.name for p in (WS / "큐").glob("*__*.txt"))
    except OSError:
        return []


def render(state, job, kind, start):
    now = datetime.now()
    lines = [f"베어타이쿤 자동실행기 진행  ({now:%H:%M:%S} 갱신, {REFRESH}초마다 · 닫기 Ctrl+C)", "=" * 72]
    elapsed = (now - start).total_seconds()
    lines.append(f"작업: {job} ({kind})   시작 {start:%H:%M}   경과 {fmt_dur(elapsed)}")
    prog, pf = stage_progress(job)
    frac, src = None, ""
    if prog and prog[1]:
        frac, src = prog[0] / prog[1], f"{prog[2]} {prog[0]}/{prog[1]}"
    started = len(state.tasks)
    if started:
        done_tasks = started - len(state.running & set(state.tasks))
        if frac is None or (frac == 0 and done_tasks):
            frac, src = done_tasks / started, f"하위 작업 {done_tasks}/{started}"
    if frac is not None:
        lines.append(f"진행: {bar(frac)} {frac * 100:4.0f}%  ({src})")
        if frac > 0:
            total = elapsed / frac
            end = start + timedelta(seconds=total)
            lines.append(f"예상 종료: {end:%H:%M}  (약 {fmt_dur(total - elapsed)} 남음, 대략값)")
        else:
            lines.append("예상 종료: 첫 단계가 끝나면 계산합니다")
    else:
        lines.append(f"진행: 진행 파일 없음({pf.name}) — 경과 시간만 표시")
    if started:
        lines.append(f"하위 작업: 시작 {started} · 실행 중 {len(state.running & set(state.tasks))} · 끝 {started - len(state.running & set(state.tasks))}")
    extra = f" · 읽은 파일 {len(state.files_read)}개" if state.files_read else ""
    lines.append(f"도구 호출 {state.tools}회 · 출력 토큰 {state.out_tokens / 1000:.1f}k · 권한 거부 {state.denied}{extra}")
    if state.limit:
        w = state.limit.get("unifiedWindows") or {}
        def pct(k):
            v = (w.get(k) or {}).get("utilization")
            return f"{v * 100:.0f}%" if isinstance(v, (int, float)) else "?"
        rs = (w.get("five_hour") or {}).get("resetsAt") or state.limit.get("resetsAt")
        rs = datetime.fromtimestamp(rs).strftime("%H:%M") if rs else "?"
        lines.append(f"Max 사용량: 5시간 {pct('five_hour')} (초기화 {rs}) · 7일 {pct('seven_day')}")
    lines.append("-" * 72)
    lines.append("최근 동작:")
    for seen, s in state.recent:
        lines.append(f"  {seen or '  이전  '}  {s}")
    if state.last_text:
        lines.append("-" * 72)
        lines.append(f"마지막 말: {state.last_text}")
    if state.result:
        lines.append(f"[끝] {str(state.result.get('result', ''))[:150]}")
    return lines


def main():
    state, cur_job, first = None, None, True
    while True:
        s = read_status()
        info = job_from_status(s)
        if info:
            job, kind, start = info
            if job != cur_job:
                state, cur_job, first = LogState(LOG / f"{job}.log"), job, True
            state.update(first)
            first = False
            out = render(state, job, kind, start)
        else:
            out = [f"베어타이쿤 자동실행기  ({datetime.now():%H:%M:%S})", "=" * 72, f"상태: {s}"]
            try:
                done = (LOG / "_완료목록.txt").read_text(encoding="utf-8-sig").strip().splitlines()[-3:]
                out += ["최근 끝난 작업:"] + [f"  {x}" for x in done]
            except OSError:
                pass
        q = queue_waiting()
        out.append("-" * 72)
        out.append(f"큐 대기 {len(q)}건" + (": " + ", ".join(q[:4]) if q else ""))
        os.system("cls" if os.name == "nt" else "clear")
        print("\n".join(out), flush=True)
        time.sleep(REFRESH)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
