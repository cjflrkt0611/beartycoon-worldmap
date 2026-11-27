"""12-3 한 번에: 만들기 → 설계도 → 검사 → 그림. python -I -X utf8 run_all.py"""
import subprocess, sys, os
H = os.path.dirname(os.path.abspath(__file__))
for a in (['gen.py', 'snap'], ['gen.py', 'schem'], ['chk.py'], ['pics.py']):
    r = subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(H, a[0])] + a[1:], capture_output=True, text=True, encoding='utf-8')
    out = r.stdout if a[0] != 'chk.py' else '\n'.join(l[:1500] for l in r.stdout.splitlines())
    print('>>>', ' '.join(a), '\n', out[-6000:], r.stderr[-3000:])
