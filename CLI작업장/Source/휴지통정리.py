"""정리 목록을 휴지통으로 보낸다(SHFileOperationW + FOF_ALLOWUNDO). 영구 삭제가 아니다.
python -I -X utf8 휴지통정리.py 1차 [--실행]
--실행 이 없으면 목록·크기만 보여 준다. 목록 근거: handoff/정리_지울목록.md
"""
import ctypes, os, re, sys
from ctypes import wintypes

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
C = os.path.join(ROOT, 'CLI작업장')
SAVES = os.path.expandvars(r'%APPDATA%\.minecraft\saves')


def size(p):
    if os.path.isfile(p):
        return os.path.getsize(p)
    return sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(p) for f in fs)


def first():
    t = []
    bk = os.path.join(C, '백업')
    t += [os.path.join(bk, d) for d in sorted(os.listdir(bk)) if re.match(r'0[3-8]-', d)]
    ed = os.path.join(C, 'Editing')
    for e in os.scandir(ed):
        if e.is_file() and os.path.splitext(e.name)[1].lower() not in ('.py', '.md', '.ps1') and \
                not (e.name.endswith('.json') and e.stat().st_size < 2**20):
            t.append(e.path)
    lg = os.path.join(C, '로그')
    t += [os.path.join(lg, f) for f in sorted(os.listdir(lg)) if f.endswith('.log') and re.match(r'\d{4}', f) and f[:4] < '0042']
    t += [os.path.join(SAVES, 'BearTycoon_W07_취합본_검토'), os.path.join(SAVES, 'BearTycoon_W07_07-0C_레아루카리아_검토')]
    return [p for p in t if os.path.exists(p)]


class SHFILEOPSTRUCTW(ctypes.Structure):
    _fields_ = [('hwnd', wintypes.HWND), ('wFunc', wintypes.UINT), ('pFrom', wintypes.LPCWSTR), ('pTo', wintypes.LPCWSTR),
                ('fFlags', ctypes.c_uint16), ('fAnyOperationsAborted', wintypes.BOOL), ('hNameMappings', ctypes.c_void_p),
                ('lpszProgressTitle', wintypes.LPCWSTR)]


def trash(paths):
    op = SHFILEOPSTRUCTW()
    op.wFunc = 3  # FO_DELETE
    op.pFrom = '\0'.join(paths) + '\0\0'
    op.fFlags = 0x40 | 0x10 | 0x400 | 0x4  # ALLOWUNDO | NOCONFIRMATION | NOERRORUI | SILENT
    return ctypes.windll.shell32.SHFileOperationW(ctypes.byref(op)), op.fAnyOperationsAborted


targets = first() if sys.argv[1] == '1차' else []
tot = 0
for p in targets:
    s = size(p); tot += s
print(f'대상 {len(targets)}개, {tot/2**30:.2f}GB')
for p in targets[:8] + (['…'] if len(targets) > 8 else []):
    print(' ', os.path.relpath(p, ROOT) if p.startswith(ROOT) else p)
if '--실행' in sys.argv:
    for i in range(0, len(targets), 20):
        r = trash(targets[i:i + 20])
        print('묶음', i // 20 + 1, '결과', r)
    left = [p for p in targets if os.path.exists(p)]
    print('남은 것', len(left), left[:5])
