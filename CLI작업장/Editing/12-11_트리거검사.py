import gzip, os, sys, json, glob
sys.path.insert(0, 'Source')
import b31_io as nbt
S = os.path.join(os.environ['APPDATA'], '.minecraft', 'saves')
for w in ('BearTycoon_W07_건축배치', 'BearTycoon_전체월드맵_둘러보기'):
    W = os.path.join(S, w); print('==', w)
    n, r = nbt.parse(gzip.decompress(open(os.path.join(W, 'level.dat'), 'rb').read()))
    dp = r['Data'][1].get('DataPacks')
    print(' 켜진 팩', dp[1]['Enabled'][1][1] if dp else None, '끈 팩', dp[1]['Disabled'][1][1] if dp else None)
    D = os.path.join(W, 'datapacks', 'bt_place', 'data')
    for t in ('load', 'tick'):
        p = os.path.join(D, 'minecraft', 'tags', 'function', t + '.json')
        print(' 태그', t, json.load(open(p, encoding='utf-8')) if os.path.exists(p) else '없음')
    F = os.path.join(D, 'bt_place', 'function')
    print(' 명령 파일', sum(len(fs) for _, _, fs in os.walk(F)) if os.path.exists(F) else 0)
    for f in ('load', 'tick'):
        p = os.path.join(F, f + '.mcfunction')
        if os.path.exists(p):
            L = open(p, encoding='utf-8').read().split('\n')
            print(' ', f, len(L), '줄;', [l[:110] for l in L if 'bt_p ' in l or 'enable' in l][:6])
    for sb in glob.glob(os.path.join(W, 'data', '**', 'scoreboard.dat'), recursive=True):
        n, r = nbt.parse(gzip.decompress(open(sb, 'rb').read()))
        d = r['data'][1] if 'data' in r else r
        objs = d['Objectives'][1][1] if 'Objectives' in d else []
        print(' 점수판', os.path.relpath(sb, W), [{k: v[1] for k, v in o.items() if k in ('Name','CriteriaName','criteria','name')} for o in objs if 'bt_p' in str(o)])
