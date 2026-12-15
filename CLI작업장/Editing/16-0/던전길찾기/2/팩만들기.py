"""2호·5호 길찾기형 함수 고치기(정본 d<N> 을 복사해 둔 이 폴더의 d<N>/ 를 고침). python -I -X utf8 팩만들기.py 2|5
2: reset 에서 다리·저울·모래시계·판 길·열쇠 문 줄을 걷고, 퍼즐 상자 물건 빼고, 표지 글 바꿈. 지름길 셋은 그대로.
5: reset 에서 문·단추·전구·감지체·소리·책 줄을 걷고, 표지·책을 길 안내·분위기 글로. 지름길 셋(레버·다락문)은 그대로."""
import sys, re, os; from pathlib import Path
HERE = Path(__file__).resolve().parent; N = int(sys.argv[1]); D = HERE.parent/str(N)/f'd{N}'
SRC = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\datapacks\bt_dungeon\data\bt_dungeon\function'))/f'd{N}'
def rd(n): return (SRC/f'{n}.mcfunction').read_text(encoding='utf8').splitlines()
def wr(n, L): (D/f'{n}.mcfunction').write_text('\n'.join(L)+'\n', encoding='utf8')
def sign_text(line, new):
    return re.sub(r'messages:\[[^\]]*\]', 'messages:['+','.join('"'+t+'"' for t in new)+']', line)
if N == 2:
    SIGN = {(4408, 11, 3686): ["서쪽 풍로실", "식은 풍로 곁에", "옛 일꾼의 상자", ""],
            (4468, 11, 3676): ["저울방", "무너진 바닥 밑은", "도르래 방 웅덩이", "(떨어져도 괜찮다)"],
            (4436, 11, 3671): ["톱니 홀 윗난간", "서쪽 벽 사다리로", "멈춘 다리 층에", "내려간다"],
            (4427, 2, 3660): ["멈춘 회전 다리", "네 갈래로", "걸어갈 수 있다", ""],
            (4437, 2, 3660): ["톱니 홀 가운데", "북 → 부품 창고", "남 → 모래시계 방", "동 → 피스톤 복도"],
            (4436, 2, 3649): ["북 → 부품 창고", "(바람 구멍 밑)", "", ""],
            (4436, 2, 3671): ["남 → 모래시계 방", "", "", ""],
            (4449, 2, 3658): ["동 → 피스톤 복도", "기계왕의 관은", "그 너머 아래", ""],
            (4413, 1, 3646): ["부품 창고", "동쪽 굴 →", "톱니 홀 북쪽 턱", ""],
            (4413, 1, 3674): ["모래시계 방", "모래가 빠진 구멍 ↓", "모래 늪 바닥(3층)", "(떨어져도 괜찮다)"],
            (4402, 1, 3680): ["멈춘 소리통", "기계 무덤의", "노래는 끝났다", ""],
            (4463, -11, 3686): ["관리인 방", "옛 관리인의", "상자", ""],
            (4462, 1, 3680): ["도르래 방", "바닥의 붉은 그림은", "옛 설계도", ""],
            (4467, 1, 3642): ["피스톤 복도", "북쪽 끝 열린 문", "→ 관리인 앞방", ""],
            (4468, 1, 3641): ["멈춘 피스톤", "판은 이제", "움직이지 않는다", ""],
            (4463, 1, 3625): ["관리인 앞방", "서쪽 문 → 관 계단", "기계왕의 관(3층)", ""]}
    CHEST = {(4402, 10, 3681): '{Items:[{Slot:11b,id:"minecraft:copper_ingot",count:6},{Slot:13b,id:"minecraft:bread",count:4},{Slot:15b,id:"minecraft:coal",count:8}]}',
             (4410, 0, 3684): '{Items:[{Slot:11b,id:"minecraft:gold_nugget",count:9},{Slot:13b,id:"minecraft:bread",count:2},{Slot:15b,id:"minecraft:iron_nugget",count:12}]}',
             (4463, -12, 3686): '{Items:[{Slot:11b,id:"minecraft:iron_ingot",count:4},{Slot:13b,id:"minecraft:bread",count:3},{Slot:15b,id:"minecraft:compass",count:1}]}'}
    out = []; drop = 0
    for l in rd('reset'):
        p = l.split()
        if l.startswith('# 2호 되돌림'):
            out.append('# 2호 되돌림(길찾기형 12/14): 지름길 셋(승강기·도르래 방 북 문·들머리 문) 닫음, 상자·항아리(빈 것)·표지 다시, 떨어진 물건 치움. 다리·문·구멍은 늘 열린 채(칸)'); continue
        if l.startswith('schedule clear bt_dungeon:d2/br_put'): drop += 1; continue
        if p and p[0] == 'setblock' and int(p[2]) == -1 and 4437 <= int(p[1]) <= 4447 and 3651 <= int(p[3]) <= 3669: drop += 1; continue      # 다리
        if p and p[0] == 'fill' and p[1:4] in (['4470', '5', '3680'], ['4470', '9', '3680'], ['4407', '-2', '3679'], ['4407', '-1', '3679']): drop += 1; continue   # 저울 바닥·모래시계
        if p and p[0] == 'setblock' and tuple(map(int, p[1:4])) in {(4465, 1, 3629), (4465, 0, 3629), (4461, 1, 3627), (4461, 0, 3627), (4402, 0, 3680)}: drop += 1; continue  # 끝 문·열쇠 문·소리통
        if p and p[0] == 'scoreboard' and p[3] in ('#d2_br', '#d2_busy', '#d2_bp', '#d2_scale', '#d2_sand', '#d2_pp', '#d2_key'): drop += 1; continue
        if p and p[0] == 'setblock' and 'decorated_pot' in l:
            l = re.sub(r',item:\{.*\}$', '}', l)
        if p and p[0] == 'setblock' and tuple(map(int, p[1:4])) in CHEST and 'chest' in p[4]:
            l = l.split('{', 1)[0] + CHEST[tuple(map(int, p[1:4]))]
        if p and p[0] == 'setblock' and tuple(map(int, p[1:4])) in SIGN and 'sign' in p[4]:
            l = sign_text(l, SIGN[tuple(map(int, p[1:4]))])
        out.append(l)
    wr('reset', out)
    # check: 그대로(안에 사람·증표·되돌림). first: 버전 3
    f = rd('first'); f[0] = '# 2호 첫 채우기(길찾기형 #d2_ver 3 으로 바뀐 뒤 한 번 더): 상자·항아리·표지 새로'; wr('first', f)
    print('reset 뺀 줄', drop, '남은 줄', len(out))
else:
    SIGN = {(2892, 16, 1308): ["별똥 샘 밑 굴", "구덩이를 감아", "세 층으로", "내려간다"],
            (2890, 16, 1308): ["끝은 맨 밑", "별똥 묘실", "증표가 있다", ""],
            (2911, 17, 1322): ["메아리 홀", "옛 별지기들이", "숨죽여 걷던 곳", ""],
            (2911, 17, 1328): ["메아리 홀", "벽의 등은", "꺼지지 않는다", ""],
            (2887, 17, 1321): ["흰 양털", "옛 별지기의", "발자국 길", ""],
            (2887, 17, 1323): ["회색 돌", "", "", ""],
            (2887, 17, 1325): ["검푸른 스컬크", "굴 밑에서", "자라 올라왔다", ""],
            (2887, 17, 1327): ["→ 동쪽: 전구 방", "↓ 남쪽 열린 문:", "구덩이 윗테", ""],
            (2887, 17, 1329): ["스컬크가 울려도", "괜찮다", "그냥 지나가라", ""],
            (2911, 17, 1323): ["→ 동쪽", "전구 방", "", ""],
            (2910, 17, 1331): ["↓ 남쪽 문", "구덩이 윗테", "밧줄 사다리로", "아래 다리"],
            (2912, 16, 1333): ["구덩이 윗테", "아래로 다리·선반", "맨 밑이 별똥 심장", ""],
            (2928, 17, 1320): ["전구 방", "", "", ""],
            (2917, 17, 1318): ["전구 방", "아홉 등이", "늘 켜져 있다", ""],
            (2924, 18, 1318): ["별지기의", "등 판", "", ""],
            (2924, 17, 1318): ["↓ 남쪽 사다리", "동쪽 선반 방", "(아래층)", ""],
            (2880, 16, 1335): ["여기서 떨어지면", "아래층 서쪽 선반", "물에 내려앉는다", "(되돌아 못 옴)"],
            (2876, 5, 1369): ["가락 방", "서쪽 벽 = 악보", "별의 높이가", "소리의 높이"],
            (2881, 5, 1369): ["단추를 누르면", "별이 노래한다", "", ""],
            (2885, 5, 1364): ["가락 방", "막다른 방", "되돌아 나가라", ""],
            (2885, 5, 1368): ["악보 밑 등", "", "", ""],
            (2887, 4, 1367): ["← 가락 방", "", "", ""],
            (2892, 4, 1367): ["← 가락 방", "(막다른 방)", "", ""],
            (2933, 5, 1360): ["별 서고", "벽의 별자리 셋", "", ""],
            (2933, 5, 1364): ["독서대의 책은", "별지기의 기록", "", ""],
            (2933, 5, 1366): ["별 서고", "막다른 방", "되돌아 나가라", ""],
            (2933, 4, 1363): ["→ 동쪽 길", "동쪽 선반 방", "", ""],
            (2935, 5, 1361): ["← 별 서고", "(막다른 방)", "", ""],
            (2904, -8, 1361): ["← 별똥 묘실", "", "", ""],
            (2901, -7, 1359): ["별똥 묘실", "", "", ""],
            (2905, -7, 1359): ["별똥 묘실", "", "", ""],
            (2904, -8, 1355): ["↓ 남쪽", "별똥 묘실", "증표가 있다", ""],
            (2896, 4, 1350): ["서쪽 선반", "← 서쪽 방 남쪽", "가락 방", ""],
            (2916, 4, 1350): ["동쪽 선반", "→ 동쪽 방 남쪽", "별 서고", ""]}
    BOOK = lambda col: ('{Book:{id:"minecraft:written_book",count:1,components:{"minecraft:written_book_content":{title:{raw:"별지기의 기록 ('+col+')"},author:"별지기",pages:['
                        '{raw:{text:"별지기의 기록\\n('+col+')\\n\\n별똥이 떨어진 밤, 우리는 구덩이를 따라 굴을 팠다.\\n\\n맨 밑 샘이 별똥의 심장이다."}},'
                        '{raw:{text:"위층 다리 가운데 구멍으로 뛰면 심장 샘에 내려앉는다.\\n\\n그 남쪽이 묘실. 별지기의 증표가 거기 있다.\\n\\n나갈 때는 묘실 사다리 꼭대기 레버."}}]}}}}')
    LECT = {(2924, 3, 1362): '보라', (2927, 3, 1362): '청록', (2930, 3, 1362): '주황'}
    out = []; drop = 0; skip = False
    for l in rd('reset'):
        p = l.split()
        if l.startswith('# 5호 되돌림'): out.append('# 5호 되돌림(길찾기형 12/14): 지름길 셋(레버·다락문) 닫음, 상자·책·표지·촛불 다시, 떨어진 물건 치움. 문 넷은 늘 열린 채(칸), 퍼즐 없음'); continue
        if l.startswith('# 문 넷 닫음'): skip = True; drop += 1; continue
        if l.startswith('# 상자 다시 채움'): skip = False
        if skip: drop += 1; continue
        if p and p[0] == 'setblock' and tuple(map(int, p[1:4])) in SIGN and 'sign' in p[4]:
            l = sign_text(l, SIGN[tuple(map(int, p[1:4]))])
        out.append(l)
    # 책: 별지기의 기록(퍼즐 책 대신)
    i = out.index('# 상자 다시 채움')
    bl = ['# 독서대 셋: 별지기의 기록(분위기·길 안내)']
    for (x, y, z), col in LECT.items():
        bl += [f'setblock {x} {y} {z} minecraft:air', f'setblock {x} {y} {z} minecraft:lectern[facing=north,has_book=true,powered=false]' + BOOK(col)]
    out[i:i] = bl
    wr('reset', out)
    f = rd('first'); wr('first', f)
    # check: 책 퍼즐 줄 걷음
    ck = [l for l in rd('check') if 'd5/books' not in l and not l.startswith('# ③')]
    wr('check', ck)
    fa = ['# 안에 사람이 있을 때 1틱마다(길찾기형 12/14: 퍼즐·들킴 판정은 걷고 떨어짐 보호만)']
    for l in rd('fast')[1:]:
        if l.startswith('# ① 소리'): break
        fa.append(l)
    wr('fast', fa)
    print('reset 뺀 줄', drop, '남은 줄', len(out), 'check', len(ck), 'fast', len(fa))
