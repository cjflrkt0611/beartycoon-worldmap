"""백업 팩과 정본 팩을 줄마다 비교. 바뀐 줄은 수 낱말 단위로 차이를 재고(모두 -32 인지),
바뀌지 않은 줄 가운데 절대 좌표처럼 보이는 것(놓친 곳)을 찾는다. 읽기만."""
import os, re, sys, json, random
from pathlib import Path
S = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\datapacks'))
B = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\백업\16-0\높이낮춤2_전\BearTycoon_W07_건축배치\datapacks')
NUM = re.compile(r'-?\d+(?:\.\d+)?')
ABS3 = re.compile(r'(?<![~^\w.$-])(-?\d+(?:\.\d+)?) (-?\d+(?:\.\d+)?) (-?\d+(?:\.\d+)?)(?![\w.])')
KW = re.compile(r'\b(setblock|fill|clone|positioned|tp|teleport|block|blocks|summon|particle|playsound|spawnpoint|setworldspawn|loot|facing|place|fillbiome|spreadplayers|loaded)\b')
out = {}
for pack in sys.argv[1:]:
    st = {'파일': 0, '줄': 0, '바뀐줄': 0, '차이수': {}, '이상한바뀜': [], '안바뀐절대좌표후보': [], '표본': [], '비함수파일다름': []}
    for fb in sorted((B/pack).rglob('*')):
        if not fb.is_file(): continue
        rel = fb.relative_to(B/pack); fs = S/pack/rel
        if not fs.exists(): st['비함수파일다름'].append(f'없음 {rel}'); continue
        if fb.suffix != '.mcfunction':
            if fb.read_bytes() != fs.read_bytes(): st['비함수파일다름'].append(str(rel))
            continue
        st['파일'] += 1
        La = fb.read_text('utf8').splitlines(); Lb = fs.read_text('utf8').splitlines()
        if len(La) != len(Lb): st['이상한바뀜'].append(f'{rel} 줄 수 {len(La)}→{len(Lb)}'); continue
        for a, b in zip(La, Lb):
            st['줄'] += 1
            if a == b:
                if not a.lstrip().startswith('#') and KW.search(a):
                    for m in ABS3.finditer(a):
                        y = float(m.group(2))
                        st['안바뀐절대좌표후보'].append(f'{rel}: {a.strip()[:200]}'); break
                continue
            st['바뀐줄'] += 1
            na = NUM.findall(a); nb = NUM.findall(b)
            if len(na) != len(nb) or NUM.sub('#', a) != NUM.sub('#', b):
                st['이상한바뀜'].append(f'{rel}\n - {a}\n + {b}'); continue
            for x, y in zip(na, nb):
                if x != y:
                    d = round(float(y) - float(x), 3); st['차이수'][str(d)] = st['차이수'].get(str(d), 0) + 1
                    if d != -32: st['이상한바뀜'].append(f'{rel}\n - {a}\n + {b}')
            st['표본'].append((str(rel), a.strip(), b.strip()))
    random.seed(32); smp = random.sample(st['표본'], min(14, len(st['표본'])))
    st['표본'] = smp
    out[pack] = st
    print(pack, '파일', st['파일'], '줄', st['줄'], '바뀐줄', st['바뀐줄'], '차이', st['차이수'], '이상', len(st['이상한바뀜']), '놓친후보', len(st['안바뀐절대좌표후보']), '비함수다름', st['비함수파일다름'][:10])
Path(__file__).with_name('팩비교.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
