"""Max 계정 실행자 셸 꼴 안내 (PreToolUse: Bash·PowerShell). 10-0 팁 정리 1위(300회↑, LESSONS C1·작업장 규칙 D1).

무인 실행(-p)에서는 복합 명령·heredoc·여러 줄 python -c 등이 권한 검사에 막혀 그대로 거부되고, 실행자가 몇 번씩 다시 시도하며 토큰을 버렸다.
설정 폴더가 .claude-max 일 때만(실행자) 막히는 꼴을 미리 거부하고 대신 쓸 방법을 알려 준다. 데스크톱 검토 세션에는 아무 영향 없음.
"""
import json, os, re, sys

if '.claude-max' not in (os.environ.get('CLAUDE_CONFIG_DIR') or '').replace('\\', '/'):
    sys.exit(0)
try:
    data = json.load(sys.stdin)
except Exception:
    sys.exit(0)
cmd = (data.get('tool_input') or {}).get('command') or ''
bad = []
if '<<' in cmd:
    bad.append('heredoc')
if re.search(r'python[0-9.]*(\.exe)?["\']?\s+(-\S+\s+)*-c\s', cmd) and '\n' in cmd:
    bad.append('여러 줄 python -c')
if re.search(r'(^|\s)cd\s+[^;&|]+(&&|;)', cmd):
    bad.append('cd 와 다른 명령 잇기')
if re.search(r'ForEach-Object|Where-Object|%\{|\$\(|Tee-Object', cmd):
    bad.append('PowerShell 스크립트 블록·하위식')
if bad:
    print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'deny',
                      'permissionDecisionReason': '실행자 권한 검사에 막히는 꼴(' + ', '.join(bad) + '). '
                      'Write 로 CLI작업장\\Source 또는 Editing 에 .py 를 만들고 `python -I -X utf8 <절대경로> <인자>` 한 줄만 실행하세요. '
                      '목록·검색·읽기는 Glob/Grep/Read. 자세히 docs/LESSONS.md C1.'}}, ensure_ascii=False))
sys.exit(0)
