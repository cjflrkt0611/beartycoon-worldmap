import shutil, os, sys, subprocess
H = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(H, '..', '..', 'Editing', '08-0_설치팩', 'bt_place')
for name, drop in (('E1', {'q', 'wl', 'wlt', 'wsm', 's', 'hs'}), ('E2', {'cl', 'gh', 'pv'})):
    D = os.path.join(H, 'pack_' + name)
    if os.path.exists(D): shutil.rmtree(D)
    shutil.copytree(SRC, D, ignore=lambda d, ns: [x for x in ns if os.path.basename(d) == 'function' and x in drop])
    for x in ('1G', '1536M'):
        print(subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(H, 'memtest.py'), name, D, x], capture_output=True, text=True, encoding='utf8').stdout.strip(), flush=True)
