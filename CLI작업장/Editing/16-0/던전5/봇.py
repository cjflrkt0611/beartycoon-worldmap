r"""시험용 아주 작은 26.2 클라이언트(내 컴퓨터 127.0.0.1 시험 서버만). 걷기·웅크리기·뛰기·단추/독서대 오른쪽 클릭·책 쪽 넘기기를 진짜 플레이어 묶음으로 보냄.
패킷 번호는 26.2 데이터 생성기 --reports 의 packets.json 에서 옮겨 적음."""
import socket, struct, threading, time, uuid, math
DIRN = {'down': 0, 'up': 1, 'north': 2, 'south': 3, 'west': 4, 'east': 5}
def vi(n):
    n &= 0xffffffff; o = b''
    while True:
        b = n & 127; n >>= 7
        if n: o += bytes([b | 128])
        else: return o + bytes([b])
def st(s): b = s.encode(); return vi(len(b)) + b
class Buf:
    def __init__(s, b): s.b = b; s.i = 0
    def vi(s):
        r = k = 0
        while True:
            c = s.b[s.i]; s.i += 1; r |= (c & 127) << k; k += 7
            if not c & 128: return r - (1 << 32) if r >> 31 else r
    def u(s, f): v = struct.unpack_from('>' + f, s.b, s.i); s.i += struct.calcsize('>' + f); return v
class Bot:
    def __init__(s, name, proto, port=25622):
        s.name = name; s.s = socket.create_connection(('127.0.0.1', port)); s.state = 'login'; s.pos = [0., 0., 0.]; s.yaw = 0.; s.sneak = False; s.tele = 0; s.menu = None; s.seq = 0; s.alive = True; s.err = None; s.ready = threading.Event(); s.bar = []; s.lk = threading.Lock(); s.ids = {}
        s.send(0, vi(proto) + st('127.0.0.1') + struct.pack('>H', port) + vi(2)); s.send(0, st(name) + uuid.uuid3(uuid.NAMESPACE_DNS, 'OfflinePlayer:' + name).bytes)
        threading.Thread(target=s.loop, daemon=True).start(); assert s.ready.wait(40), ('접속 실패', s.err, s.state)
    def send(s, i, b=b''):
        p = vi(i) + b
        with s.lk if hasattr(s, 'lk') else threading.Lock(): s.s.sendall(vi(len(p)) + p)
    def rd(s, n):
        b = b''
        while len(b) < n:
            c = s.s.recv(n - len(b))
            if not c: raise EOFError
            b += c
        return b
    def loop(s):
        try:
            while True:
                n = k = 0
                while True:
                    c = s.rd(1)[0]; n |= (c & 127) << k; k += 7
                    if not c & 128: break
                b = Buf(s.rd(n)); i = b.vi(); s.on(i, b)
        except Exception as e: s.alive = False; s.err = s.err or repr(e)
    def on(s, i, b):
        if s.state == 'login':
            if i == 2: s.send(3); s.state = 'config'; s.send(0, st('ko_kr') + b'\x05' + vi(0) + b'\x01\x7f' + vi(1) + b'\x00\x01' + vi(0))
            elif i == 0: s.err = b.b[:300]; raise EOFError
            elif i == 1: s.err = '암호화 요구(online-mode)'; raise EOFError
        elif s.state == 'config':
            if i == 14: s.send(7, vi(0))
            elif i == 4: s.send(4, b.b[b.i:])
            elif i == 5: s.send(5, b.b[b.i:])
            elif i == 3: s.send(3); s.state = 'play'
            elif i == 2: s.err = b.b[:300]; raise EOFError
        else:
            if i == 44: s.send(28, b.b[b.i:])
            elif i == 61: s.send(45, b.b[b.i:])
            elif i == 11: s.send(11, struct.pack('>f', 9.0))
            elif i == 72:
                t = b.vi(); p = b.u('6d'); y, x = b.u('2f'); rel = b.u('i')[0]
                for a in range(3): s.pos[a] = p[a] + (s.pos[a] if rel >> a & 1 else 0)
                s.yaw = y + (s.yaw if rel >> 3 & 1 else 0); s.tele += 1; s.send(0, vi(t)); s.move(); first = not s.ready.is_set(); s.ready.set()
                if first: s.send(44)
            elif i == 59: s.menu = b.vi()
            elif i == 17: s.menu = None
            elif i in (87, 121, 114): s.bar.append(b.b[b.i:].decode('utf8', 'ignore'))
            elif i == 32: s.err = b.b[:300]; raise EOFError
    def move(s, ground=True): s.send(31, struct.pack('>3d2fb', *s.pos, s.yaw, 0., int(ground)))
    def tick(s): s.send(13); time.sleep(0.05)
    def crouch(s, on): s.sneak = on; s.send(43, bytes([32 if on else 0])); s.tick(); s.tick()
    def go(s, x, z, speed=None, y=None):                       # 곧게 걷기. 돌려보내지면(순간이동) False
        sp = speed or (0.065 if s.sneak else 0.2); t0 = s.tele
        if y is not None and y > s.pos[1]: s.pos[1] = y; s.move()
        while True:
            dx, dz = x - s.pos[0], z - s.pos[2]; d = math.hypot(dx, dz)
            if d < 1e-6: break
            k = min(1, sp / d); s.yaw = math.degrees(math.atan2(-dx, dz)); s.pos[0] += dx * k; s.pos[2] += dz * k; s.move(); s.tick()
            if s.tele != t0: return False
        if y is not None and y < s.pos[1]:
            while s.pos[1] - y > 1e-6: s.pos[1] = max(y, s.pos[1] - 0.5); s.move(); s.tick()
        return s.tele == t0
    def jump(s, x, z, sp=0.28):                                # 달려 뛰기: 세로 움직임은 바닐라 식(0.42, 0.08, 0.98)
        t0 = s.tele; y0 = s.pos[1]; vy = 0.42; y = y0; air = 0
        while True:
            y += vy; vy = (vy - 0.08) * 0.98; dx, dz = x - s.pos[0], z - s.pos[2]; d = math.hypot(dx, dz); k = min(1, sp / d) if d > 1e-9 else 0
            s.yaw = math.degrees(math.atan2(-dx, dz)) if d > 1e-9 else s.yaw; s.pos[0] += dx * k; s.pos[2] += dz * k; g = y <= y0; s.pos[1] = y0 if g else y; s.move(g); s.tick(); air += 1
            if s.tele != t0: return False
            if g: s.left = math.hypot(x - s.pos[0], z - s.pos[2]); return s.left < 0.8
    def use(s, p, face):                                       # 오른쪽 클릭
        x, y, z = p; s.seq += 1; s.send(66, vi(0) + struct.pack('>Q', (x & 0x3ffffff) << 38 | (z & 0x3ffffff) << 12 | (y & 0xfff)) + vi(DIRN[face]) + struct.pack('>3f', .5, .5, .5) + b'\x00\x00' + vi(s.seq)); s.send(63, vi(0)); s.tick(); s.tick()
    def click(s, n):
        if s.menu is None: return
        s.send(17, vi(s.menu) + vi(n)); s.tick()
    def close(s): s.send(19, vi(s.menu or 0)); s.menu = None; s.tick()
    def quit(s): s.s.close(); time.sleep(0.5)
