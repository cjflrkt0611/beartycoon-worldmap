"""대화 기록(jsonl)에서 팁 정리에 쓸 부분만 뽑는다. 원본 기록은 읽기만 한다.

뽑는 것: 사용자 발화 / 그 직전 Claude의 마지막 답(보고) / 도구 오류와 그 바로 뒤 Claude의 설명.
뺀 것: 도구 입출력 본문, 생각, 시스템 알림, 문맥 압축 요약.
사용: python -I Source/팁추출.py [출력 폴더]   (기본: Editing/팁추출)
"""
import json
import os
import re
import sys
from pathlib import Path

HOME = Path(os.path.expanduser("~"))
PROJECTS = HOME / ".claude" / "projects"
SOURCES = {"검토": "C--Users----Desktop----------", "실행": "C--Users----Desktop-----------CLI---"}
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "Editing" / "팁추출"
LIM_USER, LIM_REPLY, LIM_ERR, LIM_AFTER = 2500, 1500, 400, 500
SR = re.compile(r"<system-reminder>.*?</system-reminder>", re.S)


def cut(s, n):
    s = s.strip()
    return s if len(s) <= n else s[:n] + f" …(+{len(s) - n}자)"


def texts(content):
    if isinstance(content, str):
        return [content]
    return [b.get("text", "") for b in content or [] if isinstance(b, dict) and b.get("type") == "text"]


def one_session(path):
    out, tools, last_reply, want_after, first_ts = [], {}, None, False, None
    for line in path.open(encoding="utf-8", errors="replace"):
        try:
            d = json.loads(line)
        except ValueError:
            continue
        t = d.get("type")
        if t not in ("user", "assistant") or d.get("isCompactSummary") or d.get("isMeta"):
            continue
        first_ts = first_ts or d.get("timestamp")
        ts = (d.get("timestamp") or "")[:16].replace("T", " ")
        content = (d.get("message") or {}).get("content")
        if t == "assistant":
            for b in content if isinstance(content, list) else []:
                if b.get("type") == "tool_use":
                    inp = b.get("input") or {}
                    tools[b.get("id")] = f"{b.get('name')} {cut(str(inp.get('command') or inp.get('file_path') or inp)[:200], 200)}"
            tx = "\n".join(x for x in texts(content) if x.strip())
            if tx:
                if want_after:
                    out.append(f"  [Claude 대응] {cut(tx, LIM_AFTER)}")
                    want_after = False
                last_reply = (ts, tx)
            continue
        # user
        if isinstance(content, list):
            for b in content:
                if isinstance(b, dict) and b.get("type") == "tool_result" and b.get("is_error"):
                    body = b.get("content")
                    body = "\n".join(texts(body)) if isinstance(body, list) else str(body)
                    out.append(f"  [오류 {ts}] {tools.get(b.get('tool_use_id'), '?')}\n    → {cut(body, LIM_ERR)}")
                    want_after = True
        tx = "\n".join(SR.sub("", x) for x in texts(content)).strip()
        if not tx or tx.startswith("<command-") or tx.startswith("[Request interrupted"):
            continue
        if last_reply:
            out.append(f"[Claude 마지막 답 {last_reply[0]}] {cut(last_reply[1], LIM_REPLY)}")
            last_reply = None
        out.append(f"\n### [사용자 {ts}]\n{cut(tx, LIM_USER)}")
    if last_reply:
        out.append(f"[Claude 마지막 답 {last_reply[0]}] {cut(last_reply[1], LIM_REPLY)}")
    return first_ts or "", "\n".join(out)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for kind, folder in SOURCES.items():
        for p in sorted((PROJECTS / folder).glob("*.jsonl")):
            ts, body = one_session(p)
            if not body.strip():
                continue
            name = f"{ts[:10]}_{kind}_{p.stem[:8]}.md"
            (OUT / name).write_text(f"# {kind} 세션 {p.stem} (시작 {ts[:16]})\n{body}\n", encoding="utf-8")
            rows.append((ts, kind, name, p.stat().st_size, len(body)))
    rows.sort()
    idx = ["# 팁 추출 목록", "", "| 시작 | 종류 | 파일 | 원본 MB | 추출 글자 |", "|---|---|---|---|---|"]
    idx += [f"| {r[0][:16]} | {r[1]} | {r[2]} | {r[3] / 1e6:.1f} | {r[4]:,} |" for r in rows]
    tot_src, tot_out = sum(r[3] for r in rows), sum(r[4] for r in rows)
    idx += ["", f"합계: 세션 {len(rows)}개, 원본 {tot_src / 1e6:.0f}MB → 추출 {tot_out:,}자"]
    (OUT / "_목록.md").write_text("\n".join(idx) + "\n", encoding="utf-8")
    print(idx[-1])


if __name__ == "__main__":
    main()
