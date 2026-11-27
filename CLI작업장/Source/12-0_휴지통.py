"""12-0 지울 목록을 휴지통으로 보낸다(영구 삭제 아님). 목록 파일 = 한 줄에 경로 하나(# 줄은 건너뜀).
python -I -X utf8 Source/12-0_휴지통.py <목록.txt> [--실행]   (--실행 없으면 크기만 보여 줌)
근거: review/claude/12-0_전체검토/4_결정_사용자답.md (D1-A, 2026-11-27 사용자 확인)"""
import ctypes, os, sys
from ctypes import wintypes


def size(p):
    if os.path.isfile(p):
        return os.path.getsize(p)
    return sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(p) for f in fs)


class OP(ctypes.Structure):
    _fields_ = [('hwnd', wintypes.HWND), ('wFunc', wintypes.UINT), ('pFrom', wintypes.LPCWSTR), ('pTo', wintypes.LPCWSTR),
                ('fFlags', ctypes.c_uint16), ('fAnyOperationsAborted', wintypes.BOOL), ('hNameMappings', ctypes.c_void_p),
                ('lpszProgressTitle', wintypes.LPCWSTR)]


def trash(paths):
    op = OP(); op.wFunc = 3
    op.pFrom = '\0'.join(paths) + '\0\0'
    op.fFlags = 0x40 | 0x10 | 0x400 | 0x4
    return ctypes.windll.shell32.SHFileOperationW(ctypes.byref(op)), op.fAnyOperationsAborted


ps = [os.path.abspath(os.path.expandvars(l.strip())) for l in open(sys.argv[1], encoding='utf-8') if l.strip() and not l.startswith('#')]
miss = [p for p in ps if not os.path.exists(p)]
ps = [p for p in ps if os.path.exists(p)]
tot = 0
for p in ps:
    s = size(p); tot += s
    print(f'{s/2**20:9.2f}MB  {p}')
print(f'대상 {len(ps)}개 {tot/2**20:.1f}MB, 없는 경로 {len(miss)}', miss[:5])
if '--실행' in sys.argv:
    for i in range(0, len(ps), 20):
        print('묶음', i // 20 + 1, '결과', trash(ps[i:i + 20]))
    left = [p for p in ps if os.path.exists(p)]
    print('남은 것', len(left), left[:5])
