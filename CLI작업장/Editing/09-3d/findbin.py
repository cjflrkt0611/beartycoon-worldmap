"""휴지통($I 파일)에서 원래 경로에 07-0C_ 가 들어간 항목 찾기(읽기만)"""
import os, glob
for d in glob.glob(r'C:\$Recycle.Bin\*'):
    try: fs = os.listdir(d)
    except Exception as e: print('못 읽음', d, e); continue
    for f in fs:
        if not f.startswith('$I'): continue
        try: b = open(os.path.join(d, f), 'rb').read()
        except Exception: continue
        p = b[28:].decode('utf-16-le', 'replace').split('\x00')[0]
        if '07-0C_' in p or '08-0_설치팩' in p:
            r = os.path.join(d, '$R' + f[2:])
            print(p, '→', r, os.path.exists(r), os.path.getsize(r) if os.path.isfile(r) else 'dir')
