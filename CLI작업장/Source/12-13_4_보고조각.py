"""12-13 4단계: 목록에서 보고서용 표(유형별 상위 20곳 /tp, 지역별 수, 고칠 칸 수 어림)를 뽑아 Editing\\12-13\\보고조각.md 로 쓴다(읽기만)."""
import csv, collections, pathlib, json
ED = pathlib.Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\12-13')
def rd(name):
    with open(ED/f'목록_{name}.csv', encoding='utf-8-sig') as f: r = list(csv.reader(f))
    return r[0], r[1:]
out = []
def W(s=''): out.append(s)
def spread(rows, key, n=20, mind=40):
    res = []
    for r in sorted(rows, key=key):
        x, z = int(r[0]), int(r[2])
        if all(abs(x-int(q[0])) > mind or abs(z-int(q[2])) > mind for q in res): res.append(r)
        if len(res) >= n: break
    return res
ZON = ['북부 툰드라', '바람 고원', '로비', '중앙 들판', '황혼의 숲', '화산', '사막', '엘프', '쌍둥이산·늪', '바다 섬', '남동 해안', '남서 해안']
def ztab(title, groups):
    W(f'**{title}**'); W(); W('| 구분 | 합 | '+' | '.join(ZON[:10])+' |'); W('|---|---|'+'---|'*10)
    for name, rows, zi in groups:
        c = collections.Counter(r[zi] for r in rows); W(f'| {name} | {len(rows):,} | '+' | '.join(f'{c.get(z, 0):,}' for z in ZON[:10])+' |')
    W()
_, A = rd('A_구멍'); _, B = rd('B_돌출'); _, Cc = rd('C_그릇'); _, D2 = rd('D2_재질판'); _, D3 = rd('D3_풀사이노출'); _, AW = rd('A_유체구멍')
a = [r for r in A if not r[6]]; b = [r for r in B if not r[6]]
ztab('A 구멍 (건물·인공·유체·나무 밑·동굴 입구 표시 뺀 것)', [('깊이 1 · 평탄 속', [r for r in a if r[5] == '깊이1' and r[9] == '평탄 속'], 8), ('깊이 1 · 완만', [r for r in a if r[5] == '깊이1' and r[9] == '완만'], 8), ('깊이 1 · 거친 비탈', [r for r in a if r[5] == '깊이1' and r[9] == '거친 비탈'], 8), ('깊이 2–3', [r for r in a if r[5] == '깊이2-3'], 8), ('깊이 4 이상', [r for r in a if r[5] == '깊이4+'], 8), ('(따로) 동굴 입구로 보이는 것', [r for r in A if r[6] == '동굴 입구?'], 8), ('(따로) 나무 밑', [r for r in A if r[6] == '나무 밑'], 8), ('(따로) 물·용암으로 찬 1–4칸', [r for r in AW if not r[6]], 7)])
ztab('B 돌출 (표시 뺀 것)', [('높이 1 · 평탄 속', [r for r in b if r[5] == '높이1' and r[9] == '평탄 속'], 8), ('높이 1 · 완만', [r for r in b if r[5] == '높이1' and r[9] == '완만'], 8), ('높이 1 · 거친 비탈', [r for r in b if r[5] == '높이1' and r[9] == '거친 비탈'], 8), ('높이 2–3', [r for r in b if r[5] == '높이2-3'], 8), ('높이 4 이상', [r for r in b if r[5] == '높이4+'], 8), ('(따로) 뜬 블록(밑이 공기)', [r for r in B if r[6] == '뜬 블록'], 8)])
ztab('C 닫힌 그릇', [('점수 70 이상', [r for r in Cc if float(r[5]) >= 70], 16), ('점수 60–70', [r for r in Cc if 60 <= float(r[5]) < 70], 16), ('점수 60 미만(자연스러운 분지 쪽)', [r for r in Cc if float(r[5]) < 60], 16)])
ztab('D', [('D2 재질 원·사각 판', D2, 11), ('D3 풀 사이 돌 노출', [r for r in D3 if r[4] == 'stone'], 7), ('D3 풀 사이 흙 노출', [r for r in D3 if r[4] == 'dirt'], 7)])
E = {}
for name in ('E1_뜬모래자갈', 'E2_뜬유체', 'E3_끊긴유체벽', 'E4_받침없는덮개', 'E6_뜬덩어리', 'E7_껍질밑빈칸'): E[name] = rd(name)[1]
ztab('E', [(k, v, 6 if not k.startswith('E6') else 7) for k, v in E.items()])
# 원본 대조
W('**원본 W07 대조(표시 뺀 것)**'); W(); W('| 유형 | 원본에도 있음 | 높이 바뀐 자리 | 그 밖 |'); W('|---|---|---|---|')
for nm, rows in (('A 깊이 1', [r for r in a if r[5] == '깊이1']), ('A 깊이 2–3', [r for r in a if r[5] == '깊이2-3']), ('A 깊이 4+', [r for r in a if r[5] == '깊이4+']), ('B 높이 1', [r for r in b if r[5] == '높이1']), ('B 높이 2–3', [r for r in b if r[5] == '높이2-3']), ('B 높이 4+', [r for r in b if r[5] == '높이4+'])):
    c = collections.Counter(r[10] for r in rows); W(f"| {nm} | {c.get('원본에도 있음', 0):,} | {c.get('높이 바뀐 자리', 0):,} | {c.get('재질만 바뀜/기타', 0):,} |")
c = collections.Counter(r[17] for r in Cc if float(r[5]) >= 60); W(f"| C 점수 60↑ | {c.get('원본에도 있음', 0)} | {c.get('원본과 높이 다름', 0)} | {c.get('일부 다름', 0)} |"); W()
# 고칠 칸 수 어림
W('**고칠 때 칸 수 어림**'); W()
va = sum(int(r[3])*int(r[4]) for r in a if r[5] == '깊이1' and r[9] == '평탄 속'); vb = sum(int(r[3])*int(r[4]) for r in a if r[5] != '깊이1')
W(f'- A 메우기: 깊이 1 평탄 속 {va:,}칸, 깊이 2 이상 약 {vb:,}칸(넓이×깊이, 넉넉히). 깊이 1 완만·비탈까지 다 메우면 {sum(int(r[3]) for r in a if r[5] == "깊이1"):,}칸')
W(f'- B 깎기: 높이 1 평탄 속 {sum(int(r[3]) for r in b if r[5] == "높이1" and r[9] == "평탄 속"):,}칸, 높이 2 이상 약 {sum(int(r[3])*int(r[4]) for r in b if r[5] != "높이1"):,}칸')
W(f'- C 메우기: 점수 70↑ {sum(1 for r in Cc if float(r[5]) >= 70)}곳 약 {sum(int(r[3])*int(r[4])//3 for r in Cc if float(r[5]) >= 70):,}칸, 60–70 {sum(1 for r in Cc if 60 <= float(r[5]) < 70)}곳 약 {sum(int(r[3])*int(r[4])//3 for r in Cc if 60 <= float(r[5]) < 70):,}칸(넓이×깊이÷3)')
W(f'- D3 덮기: 돌 {sum(int(r[3]) for r in D3 if r[4] == "stone"):,}칸, 흙 {sum(int(r[3]) for r in D3 if r[4] == "dirt"):,}칸')
W('- E: '+', '.join(f'{k} {sum(int(r[3]) for r in v):,}칸' for k, v in E.items())); W()
# 상위 20
def tplist(title, rows, fmt):
    W(f'**{title}**'); W()
    for i, r in enumerate(rows): W(f'{i+1}. '+fmt(r))
    W()
tplist('A 상위 20 (깊은 순, 평탄·완만한 곳 먼저; 명령은 구멍 옆 설 자리)', spread([r for r in a if int(r[4]) >= 2 and r[9] != '거친 비탈'], lambda r: (-int(r[4]), r[9] != '평탄 속')), lambda r: f'`/tp @s {r[11]} {r[12]} {r[13]}` — 구멍 ({r[0]},{r[2]}) 깊이 {r[4]}, {r[3]}칸, {r[9]}, {r[7]}, {r[8]}, {r[10]}')
tplist('A 깊이 1 평탄 속 예 10 (원본에 없던 것)', spread([r for r in a if r[5] == '깊이1' and r[9] == '평탄 속' and r[10] != '원본에도 있음'], lambda r: -int(r[3]), 10, 400), lambda r: f'`/tp @s {r[11]} {r[12]} {r[13]}` — 구멍 ({r[0]},{r[2]}) {r[3]}칸, {r[7]}, {r[8]}')
tplist('B 상위 20 (평탄·완만한 곳의 높이 2 이상)', spread([r for r in b if int(r[4]) >= 2 and r[9] != '거친 비탈'], lambda r: (-int(r[4]), r[9] != '평탄 속')), lambda r: f'`/tp @s {r[0]} {r[1]} {r[2]}` — 높이 {r[4]}, {r[3]}칸, {r[9]}, {r[7]}, {r[8]}, {r[10]}')
tplist('B 뜬 블록 10', spread([r for r in B if r[6] == '뜬 블록'], lambda r: -int(r[4]), 10, 100), lambda r: f'`/tp @s {r[0]} {r[1]} {r[2]}` — 높이 {r[4]}, {r[7]}, {r[8]}')
tplist('C 상위 20 (점수 순; 명령은 그릇 가장 깊은 자리)', spread(Cc, lambda r: -float(r[5]), 20, 60), lambda r: f'`/tp @s {r[0]} {r[1]} {r[2]}` — 점수 {r[5]}, 넓이 {r[3]}, 깊이 {r[4]}, 둥글기 {r[6]}, {r[13]} {float(r[8])*100:.0f}%, {r[16]}, {r[17]}')
tplist('D2 전부', D2, lambda r: f'`/tp @s {r[0]} {r[1]} {r[2]}` — {r[8]} {r[4]} {r[3]}칸 ({r[9]}×{r[10]}), {r[11]}')
tplist('D3 큰 것 12 (나무 열 아님)', spread([r for r in D3 if r[6] == 'False'], lambda r: -int(r[3]), 12, 200), lambda r: f'`/tp @s {r[0]} {r[1]} {r[2]}` — {r[4]} {r[3]}칸, 둘레 잔디 {float(r[5])*100:.0f}%, {r[7]}')
for k, v in E.items(): tplist(k+' 큰 순 8', spread(v, lambda r: -int(r[3]), 8, 60), lambda r: f'`/tp @s {r[0]} {r[1]} {r[2]}` — {r[3]}칸, {r[-1]}')
(ED/'보고조각.md').write_text('\n'.join(out), encoding='utf8'); print(len(out), '줄')
