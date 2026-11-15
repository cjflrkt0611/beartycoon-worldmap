"""05-0B1 요약(읽기만): 보고서용 지역별 수치 표를 찍는다. 실행: python -I Source/05-0B1_요약.py"""
import json
from pathlib import Path
WS = Path(__file__).resolve().parents[1]
d = json.loads((WS/'QA/05-0B1_검수.json').read_text(encoding='utf8')); s = json.loads((WS/'Editing/05-0B1_설계.json').read_text(encoding='utf8'))
for k, v in d['지역'].items():
    a, b = v['강도']['전'], v['강도']['후']
    print(f"| {k} | {a['덮개%']} → **{b['덮개%']}** | {b['편집칸_덮개%']} | {a['맨잔디']:,} → {b['맨잔디']:,} | {b['큰풀%(식물중)']} | {b['꽃%(식물중)']} | {a['숲바닥재질%(수관아래)']} → {b['숲바닥재질%(수관아래)']} | {a['낙엽깔개%(활엽수관아래)']} → {b['낙엽깔개%(활엽수관아래)']} |")
print()
for k, v in d['지역'].items():
    a, b = v['세재질_전'], v['세재질_후_편집칸']; c = v['세재질_후']
    f = lambda r: f"{r['칸']:,}/{r['평지600덩어리']}"
    print(f"| {k} | {f(a['andesite'])} → {f(c['andesite'])} | {f(a['podzol'])} → {f(c['podzol'])} | {f(a['coarse_dirt'])} → {f(c['coarse_dirt'])} | {b['andesite']['평지600덩어리']}/{b['podzol']['평지600덩어리']}/{b['coarse_dirt']['평지600덩어리']} | {v['짙은수관아래_회백토%']} |")
print()
for k, v in d['지역'].items():
    p0, p1, p2 = v['팔레트_전'], v['팔레트_후'], v['팔레트_후_편집칸80%창']
    q = lambda p: f"{p.get('창',0)}창 · 85%미만 {p.get('주재질85미만창','-')} ({round(100*p.get('주재질85미만비율',0),1)}%) · 중앙값 {p.get('주재질비율_분위',[0,0,0,0])[3]}" if p.get('창') else '창 없음'
    print(f"| {k} | {q(p0)} | {q(p1)} | {q(p2)} · 보조3가지↑ {p2.get('보조재질3가지이상창','-')} · 점섞임(편집칸) {p2.get('점섞임칸_편집칸','-')} |")
print()
for k, v in d['지역'].items():
    print(k, '바이옴 전', v['강도']['전']['바이옴%'], '후', v['강도']['후']['바이옴%'])
    print('   묶음별(편집칸)', v['강도']['후']['묶음별덮개%(편집칸, 그 상태 바이옴)'])
print(json.dumps({k: v for k, v in s['바이옴'].items() if k not in ('구성', '최종_섬', '최종_곧은경계', '곧은경계굽힘')}, ensure_ascii=False)[:1500])
print(json.dumps(s['지면']['층1'], ensure_ascii=False), s['지면']['청소칸'], s['지면']['바닥바뀐칸'], s['지면']['덮개바뀐칸'], len(s['지면']['꽃밭']))
print([(p['종류'], p['지름'], p['x'], p['z']) for p in s['지면']['꽃밭']])
print(json.dumps(d['리전']['바뀐리전_저장시각'], ensure_ascii=False))
