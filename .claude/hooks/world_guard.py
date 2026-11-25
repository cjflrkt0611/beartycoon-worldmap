"""월드·큐 지킴이 (PreToolUse: Bash·PowerShell·Write·Edit). 2026-11-26 반복 사고를 막으려고 만듦.

막는 것
1. 게임(javaw)이 켜져 있는데 .minecraft\\saves 안에 쓰기 → 거부. (11/18~11/23 게임이 열려 있어 데이터팩·리전 교체를 미룬 일 여러 번)
2. 월드·백업 삭제(rm·rmdir·Remove-Item·del·rd·shutil.rmtree·os.remove + saves·region·.mca·월드·백업·통합월드) → 사용자 확인(ask).
   이유: "월드파일이 날아가지 않게" (11/26 사용자). 지울 때는 확인받은 목록·휴지통으로.
3. 큐 번호 겹침: CLI작업장\\큐\\NNNN_*.txt 를 새로 쓰는데 같은 NNNN 이 큐·완료에 이미 있으면 거부. (11/25 0044 두 개)
"""
import json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def out(decision, reason):
    print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': decision,
                                             'permissionDecisionReason': reason}}, ensure_ascii=False))
    sys.exit(0)


def game_running():
    try:
        r = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True, timeout=5)
        return b'javaw.exe' in r.stdout.lower()
    except Exception:
        return False


try:
    data = json.load(sys.stdin)
except Exception:
    sys.exit(0)
tool = data.get('tool_name', '')
ti = data.get('tool_input') or {}
text = ti.get('command') or ''
path = (ti.get('file_path') or '').replace('\\', '/')
low = (text + ' ' + path).replace('\\', '/').lower()

# 3. 큐 번호 겹침 (Write 로 새 큐 파일)
if tool == 'Write' and '/cli작업장/큐/' in path.lower():
    def key(fn):  # '0026_03-3E엘프호수강b__cli.txt' -> ('0026', '03-3E엘프호수강'), 이어하기 b·c·_재개는 같은 일
        m = re.match(r'(\d{4})[a-z]?_(.*?)(?:__.*)?(?:\.txt)?$', fn)
        if not m:
            return None
        return m.group(1), re.sub(r'(_재개|[a-z])$', '', m.group(2))
    k = key(os.path.basename(path))
    if k and not os.path.exists(ti.get('file_path')):
        n = k[0]
        qdir = os.path.join(ROOT, 'CLI작업장', '큐')
        seen = []
        for d in (qdir, os.path.join(qdir, '완료'), os.path.join(ROOT, 'CLI작업장', '완료')):
            if os.path.isdir(d):
                seen += [f for f in os.listdir(d) if (key(f) or ('', ''))[0] == n and key(f) != k]
        if seen:
            out('deny', f'큐 번호 {n}이 이미 있습니다({seen[0]}). 큐·완료 폴더에서 가장 큰 번호 다음 번호를 쓰세요.')

# 2. 월드·백업 삭제
DEL = re.compile(r'(^|[\s;&|(])(rm|rmdir|del|rd|erase|remove-item|ri)\s|shutil\.rmtree|os\.remove|os\.unlink|send2trash|\.unlink\(', re.I)
WORLDY = ('saves/', '/region', '.mca', '월드', '백업', 'backup', '통합월드_', 'dimensions/')
if tool in ('Bash', 'PowerShell') and DEL.search(text) and any(w in low for w in WORLDY):
    out('ask', '월드·백업을 지우는 명령입니다. 사용자가 확인한 지울 목록에 있는 것만, 가능하면 휴지통으로 보내세요(11/26 "월드파일이 날아가지 않게").')

# 1. 게임 켜짐 + saves 쓰기
if '.minecraft/saves' in low or '/saves/beartycoon' in low:
    writes = tool in ('Write', 'Edit') or re.search(
        r'copy-item|move-item|robocopy|xcopy|\bcp\b|\bmv\b|set-content|out-file|shutil\.|>\s*\S', text, re.I)
    if writes and game_running():
        out('deny', '게임(javaw)이 켜져 있어 세계 파일을 쓰면 게임이 덮어쓰거나 깨집니다. 사용자에게 게임을 닫아 달라고 하고, 닫힌 뒤 하세요.')

sys.exit(0)
