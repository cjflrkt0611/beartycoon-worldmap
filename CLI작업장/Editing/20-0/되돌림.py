"""20-0 뿌리 메움 되돌리기: 백업 54리전을 정본에 그대로 복사하고 해시로 확인. 메움 뒤 다른 쓰기가 있었으면(리전 시각이 메운 때와 다름) 멈춤."""
import sys, json, shutil, hashlib, time, importlib.util; from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source')); B = WS/'백업/15-1/20-0_뻗은뿌리_전/region'
s = importlib.util.spec_from_file_location('g', WS/'Source/15-1_고침.py'); G = importlib.util.module_from_spec(s); s.loader.exec_module(G)
h = lambda p: hashlib.sha256(p.read_bytes()).hexdigest(); fs = sorted(B.glob('*.mca')); t = [(G.L.AR/f.name).stat().st_mtime for f in fs]
if G.game_on(): sys.exit('게임 켜짐')
print('쓴 시각', time.strftime('%m-%d %H:%M:%S', time.localtime(min(t))), '~', time.strftime('%H:%M:%S', time.localtime(max(t))))
if max(t)-min(t) > 300: sys.exit('다른 쓰기 있음')
G.lock('20-0_되돌림', True)
try:
    for f in fs: shutil.copy2(f, G.L.AR/f.name)
    print('백업과 같은 리전', sum(h(f) == h(G.L.AR/f.name) for f in fs), '/', len(fs))
finally: G.lock('20-0_되돌림', False)
