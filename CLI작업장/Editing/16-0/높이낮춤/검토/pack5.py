"""놓친 것 찾기: 안 바뀐 줄 중 위험한 꼴(글 속 3수, NBT y 키, Pos[1] 비교, 이름에 y 들어간 점수, 문법상 절대 좌표)."""
import sys, os, re; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from pack import predict
from collections import Counter, defaultdict
T3 = re.compile(r'(?<![\w.~^$])(-?\d+)[ ,]+(-?\d+)[ ,]+(-?\d+)(?![\w.])')
YK = re.compile(r'(?<![A-Za-z_])(y|y1|y2|ay|py|ty|by|fy|cy|Y|yy|y0|top|bottom|floor|height)\s*:\s*(-?\d+)')
SC = re.compile(r'scoreboard players (set|add|remove) (\S+) (\S+) (-?\d+)')
out = defaultdict(list)
for pk in sys.argv[1:]:
    o = OLD/'datapacks'/pk; n = NEW/'datapacks'/pk
    for fn in sorted(n.rglob('*')):
        if not fn.is_file() or fn.suffix not in ('.mcfunction', '.json'): continue
        rel = fn.relative_to(n).as_posix()
        L2 = fn.read_text('utf-8').split('\n'); L1 = (o/rel).read_text('utf-8').split('\n')
        for k, (a, b) in enumerate(zip(L1, L2), 1):
            tag = f'{pk}/{rel}:{k}'
            if fn.suffix == '.json':
                if re.search(r'"(y|position|block)"', b): out['json 위치'].append((tag, b.strip()[:200]))
                continue
            if b.lstrip().startswith('#'): continue
            if a == b and predict(a, None) != a: out['문법상 절대좌표인데 안 바뀜'].append((tag, b.strip()[:300]))
            for m in re.finditer(r'"(?:text|value)": "((?:[^"\\]|\\.)*)"', b):
                if T3.search(m.group(1)) and a == b: out['글속3수 안바뀜'].append((tag, m.group(1)[:150]))
            for m in YK.finditer(b): out['NBT y꼴 키:'+('바뀜' if a != b else '안바뀜')].append((tag, m.group(0), b.strip()[:250]))
            if 'Pos[1]' in b: out['Pos[1] 사용'].append((tag, b.strip()[:250]))
            for m in SC.finditer(b):
                nm = (m.group(2)+' '+m.group(3)).lower()
                if re.search(r'(^|[#_.])y|_y\b|y_|height|floor|top|alt', nm): out['점수 이름에 y'].append((tag, m.group(0), 'a!=b' if a != b else ''))
            if re.search(r'matches -?\d+\.\.-?\d*|matches \.\.-?\d+', b) and re.search(r'\b(y|py|alt|height)\b', b, re.I): out['matches+y'].append((tag, b.strip()[:250]))
            if re.search(r'\b(spreadplayers|clone|fillbiome|place|setworldspawn|spawnpoint|damage|forceload|worldborder|rotated)\b', b): out['기타 좌표 명령'].append((tag, b.strip()[:250], 'a!=b' if a!=b else ''))
            if re.search(r'Pos:|Pos"?\s*:\s*\[', b): out['Pos NBT'].append((tag, b.strip()[:250], 'a!=b' if a!=b else ''))
for k, v in out.items():
    print('##', k, len(v))
    for x in v[:25]: print('   ', json.dumps(x, ensure_ascii=False))
