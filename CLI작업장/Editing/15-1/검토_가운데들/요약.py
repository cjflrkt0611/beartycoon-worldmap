import json, sys
from pathlib import Path
D = json.load(open(Path(__file__).parent/'결과.json', encoding='utf8'))
for r in D:
    big = [m for m in r['방'] if m['칸'] >= 4]
    unreach = [m for m in big if m['닿은칸'] == 0]
    dark = [m for m in big if m['빛최대'] == 0]
    print(f"== {r['자리']} 중심{r['중심']} 일치{r['설계도일치']}")
    print('  없는이름', r['없는블록이름_설계'], r['없는블록이름_세계']); print('  상자', [(c['좌표'], c['닿음']) for c in r['상자']])
    print(f"  방{len(big)} 못닿음{len(unreach)} 빛없음{len(dark)} 총칸{sum(m['칸'] for m in big)} 어두운칸{sum(m['어두운칸'] for m in big)}")
    for m in unreach[:6]: print('   못닿은방', m)
    if r['큰구멍']: print('  구멍', r['큰구멍'])
    if r['기계']: print('  기계', r['기계'], '둔덕', r['둔덕'])
    print('  뜬', [(f['칸'], f['새칸'], f['좌표'], f['블록']) for f in r['뜬덩어리']][:8], '개수', len(r['뜬덩어리']))
    print('  잎 줄기없음', r['새줄기없는잎'], r['새줄기없는잎자리'][:3], '먼잎', r['새먼잎'], r['새먼잎자리'][:3])
    print('  턱', r['새3칸턱'], r['턱자리'][:4], '곧은', r['곧은절단최장'], r['곧은절단자리'], '판', r['평판'])
    print('  물샘', r['새물샘'], r['물샘자리'][:3], '모래', r['새걸린모래'], r['모래자리'][:3], '물속공기', r['새물속공기'], r['물속공기자리'][:3])
    print('  길', r['길최소거리'], r['길칸발자국2칸안'], '흙길', r['흙길블록최소거리'], '대신', r['현재리전으로대신'])

