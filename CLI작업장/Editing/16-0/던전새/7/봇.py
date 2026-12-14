r"""시험 도구(던전7호/봇.py 를 옮김): 26.2 시험 서버(내 컴퓨터 127.0.0.1:25637, 내가 띄운 복사본)에 들어가는 가짜 사람 + 서버 구동기. 시험7새.py 가 씀.
사람 쪽 물리는 걷기(칸 길 따라가기)와 떨어지기만 흉내 냄. 나머지(수레 타고 감, 상자 잠금, 레버·단추, 물건 옮기기)는 서버가 판정."""
import json, os, re, socket, struct, subprocess, threading, time, uuid, zipfile, queue, math
from pathlib import Path
HERE = Path(__file__).resolve().parent; S = HERE / '서버'; PORT = 25637
JAVA = os.path.expandvars(r'%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_8wekyb3d8bbwe\LocalCache\Local\runtime\java-runtime-epsilon\windows-x64\java-runtime-epsilon\bin\java.exe')
RP = HERE.parents[1] / '던전7호/서버/보고/reports'   # 26.2 데이터 생성기 보고(옛 7호 시험 때 뽑은 것, 읽기만)
PK = json.load(open(RP / 'packets.json')); BLK = json.load(open(RP / 'blocks.json'))
SID = {s['id']: (n.split(':')[1], s.get('properties', {})) for n, b in BLK.items() for s in b['states']}
def pid(st, dr, n): return PK[st][dr]['minecraft:' + n]['protocol_id']
CB = {st: {v['protocol_id']: k.split(':')[1] for k, v in PK[st]['clientbound'].items()} for st in ('login', 'configuration', 'play')}
PROTO = json.loads(zipfile.ZipFile(os.path.expandvars(r'%APPDATA%\.minecraft\versions\26.2\26.2.jar')).read('version.json'))['protocol_version']


class Srv:
    def __init__(s):
        s.log = open(S / 'out.log', 'a', encoding='utf8'); s.lines = []
        s.p = subprocess.Popen([JAVA, '-Xmx1024M', '-Dcom.mojang.eula.agree=true', '-Dfile.encoding=UTF-8', '-Dstdin.encoding=UTF-8', '-Dstdout.encoding=UTF-8', '-cp', (S / 'cp.txt').read_text().strip(), 'net.minecraft.server.Main', '--nogui'], cwd=S, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        (S / 'pid.txt').write_text(str(s.p.pid)); threading.Thread(target=s._rd, daemon=True).start(); s.until('Done \\(', 240)
    def _rd(s):
        for b in s.p.stdout: l = b.decode('utf8', 'replace').rstrip(); s.lines.append(l); s.log.write(l + '\n'); s.log.flush()
    def until(s, rx, t=10, frm=0):
        e = time.time() + t; i = frm
        while time.time() < e:
            while i < len(s.lines):
                if re.search(rx, s.lines[i]): return s.lines[i]
                i += 1
            if s.p.poll() is not None: raise SystemExit('서버가 꺼짐')
            time.sleep(.01)
        return None
    def cmd(s, c): s.p.stdin.write((c + '\n').encode('utf8')); s.p.stdin.flush()
    def ask(s, c, t=5):                                  # 명령 하나의 답(표시 줄 사이)
        k = uuid.uuid4().hex[:8]; a = len(s.lines); s.cmd(c); s.cmd(f'say Q{k}'); s.until(f'Q{k}', t, a); return [re.sub(r'^\[.*?\] \[.*?\]: ', '', l) for l in s.lines[a:] if f'Q{k}' not in l]
    def yes(s, cond):                                    # execute if/unless 줄의 참·거짓
        return any('Test passed' in l for l in s.ask(f'execute {cond}'))
    def num(s, n): r = ' '.join(s.ask(f'scoreboard players get {n} bt_dg')); g = re.search(r'has (-?\d+)', r); return int(g.group(1)) if g else None
    def stop(s): s.cmd('stop'); s.p.wait(60); s.log.close()


def vi(n):
    n &= 0xffffffff; o = b''
    while True:
        b = n & 127; n >>= 7
        if n: o += bytes([b | 128])
        else: return o + bytes([b])
def st_(t): b = t.encode(); return vi(len(b)) + b
def bpos(p): return struct.pack('>q', (lambda v: v - (1 << 64) if v >> 63 else v)(((p[0] & 0x3FFFFFF) << 38) | ((p[2] & 0x3FFFFFF) << 12) | (p[1] & 0xFFF)))


class Rd:
    def __init__(s, b): s.b = b; s.i = 0
    def vi(s, n=5):
        r = 0
        for k in range(10):
            c = s.b[s.i]; s.i += 1; r |= (c & 127) << (7 * k)
            if not c & 128: break
        return r - (1 << 32) if n == 5 and r >> 31 else r
    def f(s, fmt): v = struct.unpack_from('>' + fmt, s.b, s.i); s.i += struct.calcsize('>' + fmt); return v if len(v) > 1 else v[0]


class Bot:
    def __init__(s, name='Tester'):
        s.name = name; s.pos = None; s.rot = (0., 0.); s.ground = True; s.sneak = False; s.riding = False; s.blocks = {}; s.ent = {}; s.screen = None; s.seq = 0; s.bar = []; s.hp = []; s.tp = 0; s.state = 'login'; s.lock = threading.Lock(); s.err = None; s.alive = True; s.trace = []; s.auto = True
        s.k = socket.create_connection(('127.0.0.1', PORT)); s.k.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        s.raw(0, vi(PROTO) + st_('localhost') + struct.pack('>H', PORT) + vi(2)); s.raw(pid('login', 'serverbound', 'hello'), st_(name) + uuid.uuid3(uuid.NAMESPACE_OID, name).bytes)
        threading.Thread(target=s._rd, daemon=True).start(); e = time.time() + 40
        while s.pos is None and time.time() < e and not s.err: time.sleep(.05)
        if s.pos is None: raise SystemExit(f'봇 접속 못 함 {s.state} {s.err}')
        s.send('player_loaded'); threading.Thread(target=s._tick, daemon=True).start()
    def raw(s, i, b=b''):
        d = vi(i) + b
        with s.lock: s.k.sendall(vi(len(d)) + d)
    def send(s, n, b=b''): s.raw(pid(s.state, 'serverbound', n), b)
    def _rx(s, n):
        o = b''
        while len(o) < n:
            c = s.k.recv(n - len(o))
            if not c: raise EOFError
            o += c
        return o
    def _rd(s):
        try:
            while True:
                n = k = 0
                while True:
                    c = s._rx(1)[0]; n |= (c & 127) << k; k += 7
                    if not c & 128: break
                r = Rd(s._rx(n)); i = r.vi()
                try: s.on(CB[s.state].get(i), r)
                except (struct.error, IndexError) as e: print('봇 읽기 오류', s.state, CB[s.state].get(i), e)
        except (EOFError, OSError) as e: s.alive = False; s.err = s.err or repr(e)
    def on(s, n, r):
        if s.state == 'login':
            if n == 'login_finished': s.send('login_acknowledged'); s.state = 'configuration'; s.send('client_information', st_('ko_kr') + bytes([4]) + vi(0) + b'\x01\x7f' + vi(1) + b'\x00\x01' + vi(0))
            elif n == 'login_disconnect': s.err = r.b[:300]
        elif s.state == 'configuration':
            if n == 'select_known_packs': s.send(n, vi(0))
            elif n == 'finish_configuration': s.send(n); s.state = 'play'
            elif n == 'keep_alive': s.send(n, r.b[r.i:])
            elif n == 'ping': s.send('pong', r.b[r.i:])
            elif n == 'disconnect': s.err = r.b[:300]
        else:
            if n == 'keep_alive': s.send(n, r.b[r.i:])
            elif n == 'ping': s.send('pong', r.b[r.i:])
            elif n == 'disconnect': s.err = r.b[:400].decode('utf8', 'replace')
            elif n == 'chunk_batch_finished': s.send('chunk_batch_received', struct.pack('>f', 20.))
            elif n == 'player_position':
                t = r.vi(); v = r.f('8d') if False else r.f('6d'); yp = r.f('2f'); fl = r.f('i'); o = s.pos or (0, 0, 0)
                s.pos = tuple(v[k] + (o[k] if fl >> k & 1 else 0) for k in range(3)); s.vy = 0.; s.tp += 1
                s.send('accept_teleportation', vi(t)); s.send('move_player_pos_rot', struct.pack('>3d2fB', *s.pos, *yp, 0))
            elif n == 'block_update': p = r.f('q'); s.blocks[(p >> 38, (p << 52 & (1 << 64) - 1) >> 52, (p << 26 & (1 << 64) - 1) >> 38)] = None; x = p >> 38; y = p & 0xfff; z = p >> 12 & 0x3ffffff; s.blocks[(x, y - 4096 if y > 2047 else y, z - (1 << 26) if z >> 25 else z)] = SID[r.vi()]
            elif n == 'section_blocks_update':
                p = r.f('q'); sx = p >> 42; sy = p & 0xfffff; sz = p >> 20 & 0x3fffff; sy = sy - (1 << 20) if sy >> 19 else sy; sz = sz - (1 << 22) if sz >> 21 else sz
                for _ in range(r.vi()): v = r.vi(10); l = v & 4095; s.blocks[(sx * 16 + (l >> 8), sy * 16 + (l & 15), sz * 16 + (l >> 4 & 15))] = SID[v >> 12]
            elif n == 'open_screen': s.screen = r.vi()
            elif n == 'container_close': s.screen = None
            elif n == 'container_set_content': cid = r.vi(); s.cstate = r.vi()
            elif n == 'set_action_bar_text': s.bar.append((time.time(), ''.join(re.findall(r'[가-힣A-Za-z0-9 .,—·:]+', r.b[r.i:].decode('utf8', 'replace')))))
            elif n == 'set_health': s.hp.append(r.f('f'))
            elif n == 'set_passengers': v = r.vi(); ps = [r.vi() for _ in range(r.vi())]; s.riding = v if s.eid in ps else False if s.riding == v else s.riding
            elif n == 'add_entity': v = r.vi(); r.i += 16; s.ent[v] = r.vi()
            elif n == 'remove_entities': [s.ent.pop(r.vi(), None) for _ in range(r.vi())]
            elif n == 'login': s.eid = r.f('i')
    def _tick(s):                                        # 1틱마다 자리 보고(서 있거나 움직이는 중)
        nx = time.time()
        while s.alive:
            if s.auto and s.state == 'play':
                try:
                    s.send('player_input', bytes([0x20 if s.sneak else 0]))
                    if not s.riding: s.send('move_player_pos', struct.pack('>3dB', *s.pos, 1 if s.ground else 0))
                    s.send('client_tick_end')
                except OSError: return
            nx += .05; time.sleep(max(0, nx - time.time()))
    # ---------------- 하는 일
    def use(s, p, face=1):
        s.seq += 1; s.send('use_item_on', vi(0) + bpos(p) + vi(face) + struct.pack('>3f', .5, .5, .5) + b'\x00\x00' + vi(s.seq)); s.send('swing', vi(0)); time.sleep(.3)
    def hold(s, i): s.send('set_carried_item', struct.pack('>h', i)); time.sleep(.1)
    def click(s, slot, button=0, mode=0): s.send('container_click', vi(s.screen) + vi(getattr(s, 'cstate', 0)) + struct.pack('>hb', slot, button) + vi(mode) + vi(0) + b'\x00'); time.sleep(.12)
    def mount(s, e): s.send('interact', vi(e) + vi(0) + b'\x00' + b'\x00'); time.sleep(.4)
    def close(s):
        if s.screen is not None: s.send('container_close', vi(s.screen)); s.screen = None; time.sleep(.15)
    def go(s, path):                                     # [(x,y,z) 발 자리…] 를 0.25칸씩
        n0 = s.tp
        for (x, y, z) in path:
            while True:
                if s.tp != n0: return False              # 서버가 되돌려 놓음
                px, py, pz = s.pos; dy = y - py; dh = math.hypot(x - px, z - pz)
                if dy > 1e-6: s.pos = (px, py + min(.3, dy), pz)      # 먼저 오르고
                elif dh > 1e-6: k = min(1, .25 / dh); s.pos = (px + (x - px) * k, py, pz + (z - pz) * k)
                elif dy < -1e-6: s.pos = (px, py + max(-.3, dy), pz)
                else: break
                time.sleep(.05)
        return True
    def fall(s, solid_y, stop_y, maxt=60):               # 떨어지기: solid_y() = 지금 닫힌 문의 윗면들. 닿으면 섬
        v = 0.; n0 = s.tp; s.ground = False
        for t in range(maxt):
            if s.tp != n0: s.ground = True; return 'tp', t
            x, y, z = s.pos; v = (v - .08) * .98; ny = y + v; hit = [g for g in solid_y() if ny <= g <= y + 1e-6]
            if hit: s.pos = (x, max(hit), z); s.ground = True; return '걸림', t
            if ny <= stop_y: s.pos = (x, stop_y, z); time.sleep(.05); s.ground = True; return '물', t
            s.pos = (x, ny, z); time.sleep(.05)
        return '안 끝남', maxt
