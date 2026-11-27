"""바닐라 26.2 서버로 새 세계를 만들고, 바이옴 위치를 찾아 주변 청크만 생성한다(스크래치 전용).
python -I -X utf8 vdrv.py <폴더> <level-type normal|amplified> <seed> <반폭> <바이옴,...>"""
import subprocess, time, os, sys, re, json
from pathlib import Path
SRV = Path(sys.argv[1]); lt = sys.argv[2]; seed = sys.argv[3]; R = int(sys.argv[4]); biomes = sys.argv[5].split(',')
port = 25611 if lt == 'normal' else 25612
(SRV/'server.properties').write_text(f"""level-seed={seed}
level-type=minecraft\:{lt}
level-name=world
online-mode=false
server-port={port}
enable-query=false
enable-rcon=false
spawn-protection=0
max-tick-time=-1
view-distance=4
simulation-distance=4
generate-structures=true
pause-when-empty-seconds=-1
""", encoding='utf8')
(SRV/'eula.txt').write_text('eula=true\n')
os.chdir(SRV)
J = os.path.expandvars(r'%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_8wekyb3d8bbwe\LocalCache\Local\runtime\java-runtime-epsilon\windows-x64\java-runtime-epsilon\bin\java.exe')
log = SRV/'out.log'
p = subprocess.Popen([J, '-Xmx6G', '-Dcom.mojang.eula.agree=true', '-cp', (SRV/'cp.txt').read_text().strip(), 'net.minecraft.server.Main', '--nogui'],
                     stdin=subprocess.PIPE, stdout=open(log, 'w', encoding='utf8'), stderr=subprocess.STDOUT)
def txt(): return log.read_text(encoding='utf8', errors='replace')
def send(s): p.stdin.write((s+'\n').encode()); p.stdin.flush()
t0 = time.time()
while p.poll() is None and 'Done (' not in txt():
    if time.time()-t0 > 900: break
    time.sleep(1)
print('done', round(time.time()-t0), flush=True)
send('gamerule random_tick_speed 0')
spots = {}
for b in biomes:
    send(f'locate biome minecraft:{b}'); time.sleep(0.5)
    for _ in range(120):
        m = re.findall(r'nearest minecraft:'+b+r' is at \[(-?\d+), [^,]+, (-?\d+)\]', txt())
        if m or re.search(r'Could not find a biome of type "?minecraft:'+b, txt()): break
        time.sleep(1)
    if m: spots[b] = (int(m[-1][0]), int(m[-1][1]))
print('spots', spots, flush=True)
json.dump(spots, open(SRV/'spots.json', 'w'))
# 겹치지 않게: 앞의 자리에서 R*2 안이면 건너뜀
used = []
for b, (x, z) in spots.items():
    if any(abs(x-u[0]) < 2*R and abs(z-u[1]) < 2*R for u in used): continue
    used.append((x, z))
json.dump(used, open(SRV/'used.json', 'w'))
for (x, z) in used:
    cx0, cz0 = (x-R)//16, (z-R)//16; cx1, cz1 = (x+R)//16, (z+R)//16
    for a in range(cx0, cx1+1, 16):
        for c in range(cz0, cz1+1, 16):
            send(f'forceload add {a*16} {c*16} {min(a+15,cx1)*16} {min(c+15,cz1)*16}')
            time.sleep(12)
            send('forceload remove all'); time.sleep(0.5)
    print('area', x, z, round(time.time()-t0), flush=True)
send('save-all flush'); time.sleep(20); send('stop')
p.wait(timeout=600)
print('exit', p.returncode, round(time.time()-t0), flush=True)
