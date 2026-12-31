"""시범 여섯 자리 일곱 명(1~6)과 둘째 묶음(7~, 카드2.py). 자리·모습·대사·소품은 여기 한 곳에만 적는다(팩·그림·표가 모두 이 파일을 읽음).
자리 y = 발이 닿는 높이. 앉음=True면 y는 앉는 면. yaw 0 남, 90 서, 180 북, -90 동.
소품: ('b',블록상태,x,y,z(낮은 모서리),(가로,높이,세로),yaw) / ('i',아이템,x,y,z(가운데),크기,yaw,눕힘)"""
M={
'bittul':dict(이름='비뚤이',누구='지도쟁이(떠돌이)',slim=False,키=1.,손='minecraft:map',팔=False,돌아봄=True,목소리=1.15),
'teobeok':dict(이름='터벅',누구='마구간지기(소문꾼)',slim=False,키=1.,손='minecraft:brush',팔=True,돌아봄=True,목소리=.8),
'hanadul':dict(이름='하나둘',누구='돌 세는 아이(소문꾼)',slim=True,키=.7,손='minecraft:stick',팔=True,돌아봄=True,목소리=1.6),
'ssaegeun':dict(이름='쌔근 할머니',누구='뼈에 담요 덮는 할머니(곁지기)',slim=True,키=.95,손='minecraft:magenta_carpet',팔=False,돌아봄=False,목소리=1.),
'ppodeuk':dict(이름='뽀득',누구='석상 닦는 사람(곁지기)',slim=False,키=1.,손='minecraft:wet_sponge',팔=True,돌아봄=True,목소리=1.05),
'cheombeong':dict(이름='첨벙',누구='낚시꾼(소문꾼)',slim=False,키=1.,손='minecraft:fishing_rod',팔=False,돌아봄=False,목소리=.85),
'pongdang':dict(이름='퐁당',누구='낚시꾼(소문꾼)',slim=True,키=1.,손='minecraft:fishing_rod',팔=False,돌아봄=False,목소리=1.3),
}
C=['magenta_wool','white_wool','pink_wool','light_blue_wool','yellow_wool']
담요=[('b',C[(i*2+j*3)%5],2775+i,-2,2094+j,(1,.07,1),0) for i in range(2) for j in range(4)]+[('b',C[(j*3+4)%5],2777,-2.9+.07-(j%2)*.25,2094+j,(.07,.9+(j%2)*.25,1),0) for j in range(4)]
G=[
dict(번호=1,자리='새벽녘마을 서쪽 들머리 망루',사람={'bittul':(2569.5,75,3309.5,105,8,False)},보기=(2574,75,3304),
 소품=[('b','barrel[facing=up]',2570.5,75,3311.0,(.75,.75,.75),0),('i','minecraft:filled_map',2570.87,75.78,3311.37,.6,20,True),('i','minecraft:compass',2570.65,75.8,3311.65,.3,-30,True),('i','minecraft:paper',2568.4,75.03,3310.9,.5,40,True),('i','minecraft:paper',2570.3,75.03,3308.4,.5,-15,True)],
 가리킴=[('이 빠진 성벽',2401,2557,'북'),('따그닥 마구간',2854,3498,'남동')],
 말=[dict(때='성벽을 보고 돌아왔을 때 한 번',있음=['m_bittul','m_hanadul'],없음=['d_bittul'],줌='d_bittul',줄=[('bittul','성벽이 정말 있었어? 그럼 이번 지도는 맞은 거네!'),('bittul','잠깐, 나 지금 지도 거꾸로 들고 있지?')]),
  dict(때='처음',있음=[],없음=['m_bittul'],줌='m_bittul',줄=[('bittul','이상하네. 내 지도엔 여기가 바다인데.'),('bittul','발이 젖지 않는 걸 보니 또 틀렸나 봐. 벌써 일곱 장째야.'),('bittul','북쪽 들판에 이 빠진 성벽이 있대. 가 보고 진짜 있으면 나한테도 알려 줘.')]),
  dict(때='다시',있음=[],없음=[],줌=None,줄=[('bittul','남동쪽 줄무늬 천막은 마구간이야. 그건 확실해. 두 번이나 부딪혔거든.')])],
 혼잣말=[[('bittul','어, 북쪽이 어디더라.')],[('bittul','접은 자국이 강인 줄 알았네.')],[('bittul','이번엔 맞을 거야. 아마.')],[('bittul','누가 지도를 뒤집어 놨어?')]]),
dict(번호=2,자리='따그닥 마구간',사람={'teobeok':(2861.1,94,3496.1,-90,12,False)},말='',보기=(2857,94,3499),
 동물=('minecraft:horse',2862.4,94,3496.1,0),
 소품=[('b','hay_block',2859.2,94,3497.4,(.7,.7,.7),0),('b','cauldron',2863.6,94,3497.3,(.55,.5,.55),0),('i','minecraft:carrot',2859.55,94.73,3497.75,.4,35,True)],
 가리킴=[('사쿠나 언덕',1885,3850,'서'),('그믐달마을',1980,4230,'남서'),('들머리 망루',2570,3310,'북서')]),
dict(번호=3,자리='이 빠진 성벽',사람={'hanadul':(2396.5,-9,2568.5,180,-22,False)},보기=(2399.5,-9,2565),
 소품=[('b',b,x,-9,z,(s,s*.8,s),0) for b,x,z,s in (('cobblestone',2397.3,2568.0,.3),('andesite',2397.75,2568.1,.24),('stone',2398.1,2568.0,.28),('mossy_cobblestone',2398.55,2568.1,.22),('cobblestone',2398.9,2568.0,.26),('stone',2399.35,2568.15,.2))],
 가리킴=[('거인의 뼈',2740,2088,'북동'),('쓰러진 왕의 거상',1421,2633,'서')],
 말=[dict(때='할머니를 만나고 돌아왔을 때 한 번',있음=['m_hanadul','m_ssaegeun'],없음=['d_hanadul'],줌='d_hanadul',줄=[('hanadul','우리 할머니 봤어? 또 저녁 먹으래?'),('hanadul','열까지만 더 세고 갈게. 진짜야!')]),
  dict(때='처음',있음=[],없음=['m_hanadul'],줌='m_hanadul',줄=[('hanadul','하나, 둘, 셋… 에이, 말 거니까 까먹었잖아!'),('hanadul','이 성벽 이가 몇 개 빠졌나 세는 중이야. 할머니는 왜 세냐는데, 안 궁금해?'),('hanadul','우리 할머니는 북동쪽 큰 뼈 옆에 있어. 서쪽 숲엔 돌로 된 왕이 누워 있고.')]),
  dict(때='다시',있음=[],없음=[],줌=None,줄=[('hanadul','아까 스물까지 셌는데… 몰라, 처음부터!')])],
 혼잣말=[[('hanadul','스물하나, 스물둘…')],[('hanadul','저건 이야, 구멍이야?')],[('hanadul','안 돼, 처음부터 다시!')],[('hanadul','돌이 나보다 나이 많대.')]]),
dict(번호=4,자리='거인의 뼈',사람={'ssaegeun':(2779.5,-6.5,2096.5,-10,10,True)},보기=(2782,-7,2100),
 소품=[('b','spruce_stairs[facing=north]',2779,-7,2096,(1,1,1),0),('b','white_wool',2780.4,-7,2096.9,(.3,.3,.3),0),('b','pink_wool',2780.75,-7,2096.6,(.24,.24,.24),0),('b','lantern',2778.1,-7,2097.2,(1,1,1),0)]+담요,
 가리킴=[('별이 잠든 호수',2880,1480,'북')],
 말=[dict(때='처음',있음=[],없음=['m_ssaegeun'],줌='m_ssaegeun',선물=('minecraft:baked_potato','담요 밑에서 익은 감자',2),줄=[('ssaegeun','다들 무서운 거인이라는데, 나는 그냥 잠꾸러기였다고 봐.'),('ssaegeun','이 들판 이름이 왜 드르렁이겠니. 밤에 가만히 귀를 대 보렴.'),('ssaegeun','북쪽 단풍 숲 호수엔 별이 잠들어 있단다. 이 동네는 온통 자는 것뿐이야.')]),
  dict(때='손주를 만난 뒤 한 번',있음=['m_ssaegeun','m_hanadul'],없음=['d_ssaegeun'],줌='d_ssaegeun',줄=[('ssaegeun','성벽에서 돌 세던 애를 봤다고? 저녁 식는다고 전해 주렴.')]),
  dict(때='다시',있음=[],없음=[],줌=None,줄=[('ssaegeun','뒤척이면 담요가 흘러내려서 말이다. 자리를 못 비워.')])],
 혼잣말=[[('ssaegeun','춥지? 덮어 줄게.')],[('ssaegeun','쉬이, 잘 잔다.')],[('ssaegeun','코는 어디로 골았을꼬.')],[('ssaegeun','우리 애는 밥은 먹었나.')]]),
dict(번호=5,자리='쓰러진 왕의 거상',사람={'ppodeuk':(1419.3,7,2637.5,-90,5,False)},보기=(1415.5,3,2641),
 소품=[('b','water_cauldron[level=3]',1418.2,7,2636.2,(.42,.42,.42),0),('b','moss_block',1418.2,7,2638.0-.2,(.22,.16,.22),0)],
 가리킴=[('깊은숨폭포',1310,2820,'남서'),('꾸벅할배나무',1020,2880,'남서')],
 말=[dict(때='처음',있음=[],없음=['m_ppodeuk'],줌='m_ppodeuk',줄=[('ppodeuk','코부터 닦는 중이야. 왕도 코는 닦아야지.'),('ppodeuk','누구였는지는 몰라. 추울까 봐 이끼 이불은 조금 남겨 뒀어.'),('ppodeuk','남서쪽 벼랑 틈 폭포에 가 봤어? 꼭 사람처럼 깊은 숨을 쉬어.')]),
  dict(때='다시',있음=[],없음=[],줌=None,줄=[('ppodeuk','그 폭포 너머 큰 나무가 앓는대. 닦아 주러 갔더니 활부터 들더라고.')])],
 혼잣말=[[('ppodeuk','뽀득, 뽀득.')],[('ppodeuk','콧구멍이 제일 힘들어.')],[('ppodeuk','재채기하면 큰일인데.')],[('ppodeuk','왕도 세수는 해야지.')]]),
dict(번호=6,자리='강 위 긴 돌다리',사람={'cheombeong':(3997.5,-6,2745.5,90,18,True),'pongdang':(4001.5,-6,2745.5,-90,14,True)},보기=(3999.5,-7,2749.5),
 소품=[('b','barrel[facing=up]',3998.2,-7,2746.05,(.55,.55,.55),0),('i','minecraft:cod',3998.47,-6.42,2746.32,.45,30,True),('b','water_cauldron[level=3]',4000.35,-7,2746.1,(.42,.42,.42),0),('i','minecraft:salmon',3999.9,-6.97,2746.3,.4,70,True)],
 가리킴=[('매마린마을',5208,3103,'동'),('유성의 폭포',4314,1978,'북')],
 말=[dict(때='처음',있음=[],없음=['m_duo'],줌='m_duo',줄=[('cheombeong','해 뜨는 쪽은 모래뿐이라니까.'),('pongdang','모래 한가운데 물 맑은 마을이 있거든? 네가 가다가 돌아온 거잖아.'),('cheombeong','그럴 바엔 북쪽 고원 밑 폭포나 가지. 별똥별이 떨어진 데라던데.')]),
  dict(때='두 번째에 한 번',있음=['m_duo'],없음=['d_duo'],줌='d_duo',선물=('minecraft:cooked_cod','로건이 잡은 제일 큰 생선',1),줄=[('pongdang','이거 가져가. 저 사람이 잡은 것 중에 제일 커.'),('cheombeong','내가 잡은 걸 왜 네가 줘?')]),
  dict(때='다시',있음=[],없음=[],줌=None,줄=[('cheombeong','쉿. 물고기 다 도망가.'),('pongdang','아까부터 제일 시끄러운 게 누군데.')])],
 혼잣말=[[('cheombeong','물었다! 아, 아니네.'),('pongdang','오늘만 열두 번째야.')],[('pongdang','누가 한숨 쉬래?'),('cheombeong','바람 소리야.')],[('cheombeong','네 그림자 때문에 안 물어.'),('pongdang','해가 저쪽인데?')],[('pongdang','내 바구니가 더 무거워.'),('cheombeong','그거 돌이잖아.')]]),
]
G[1]['말']=[dict(때='처음',있음=[],없음=['m_teobeok'],줌='m_teobeok',줄=[('teobeok','쉿. 얘가 방금 잠들었어.'),('teobeok','해 지는 쪽 산 중턱에 큰 벚나무가 있거든. 꽃 냄새만 맡으면 얘가 안 돌아와.'),('teobeok','남서쪽 늪은 말이 싫어해. 장대 위에 집을 짓고 사는 사람들은 좋아하던데.')]),
  dict(때='다시',있음=[],없음=[],줌=None,줄=[('teobeok','길은 지도쟁이한테 묻지 마. 북서쪽 망루에 서 있는 애 말이야.')])]
G[1]['혼잣말']=[[('teobeok','착하지, 착하지.')],[('teobeok','꼬리에 또 도깨비풀이네.')],[('teobeok','코 고는 말은 처음 봐.')],[('teobeok','한 번만 더 빗자.')]]
# ── 둘째 묶음(카드2.py + 자리2.json)
import json as _j,pathlib as _p
if (_p.Path(__file__).parent/'자리2.json').exists():
    from 카드2 import G2,M2,가리킴2
    M.update(M2); _S={r['자리']:r for r in _j.loads((_p.Path(__file__).parent/'자리2.json').read_text(encoding='utf8'))}
    for _i,_g in enumerate(G2,7):
        _r=_S[_g['자리']]; _k=_g['사람']; _n={M2[a]['이름']:a for a in _k}
        def _l(t): 
            a,_,b=t.partition(': '); return (_n[a],b) if len(_k)>1 else (_k[0],t)
        G.append(dict(번호=_i,마을=_g['마을'],자리=_g['자리'],사람={a:(*v[:3],((v[3]+180)%360)-180,4,False) for a,v in _r['사람'].items()},보기=tuple(_r['보기']),소품=[],가리킴=가리킴2.get(_g['자리'],[]),
          말=[dict(때='처음',있음=[],없음=['m_'+_k[0]],줌='m_'+_k[0],줄=[_l(t) for t in _g['처음']]),dict(때='다시',있음=[],없음=[],줌=None,줄=[_l(t) for t in _g['다시']])],혼잣말=[[_l(t) for t in b.split('|')] for b in _g['혼']]))
for _g,_v in zip(G,('새벽녘마을','산들바람언덕','드르렁들판','드르렁들판','꾸벅나른숲','드르렁들판')): _g['마을']=_v
from 이름모습 import N as _N   # 37-6 새 이름·종족·키
for _k,(_a,_b,_c) in _N.items(): M[_k].update(옛이름=M[_k]['이름'],이름=_a,종족=_b,키=_c); M[_k]['slim']=M[_k]['slim'] or _b=='잎귀'
# 37-9 약사 페넬은 그믐달마을 토디네 솥 앞으로 옮김(사용자 12/31)
_g=next(g for g in G if 'monggeul' in g['사람']); _g.update(마을='그믐달마을',자리='토디네 솥 앞',사람={'monggeul':(2036.5,-7,4116.5,-45,4,False)},보기=(2033.5,-7,4116.5))
_g=next(g for g in G if 'euracha' in g['사람']); _g['사람'].update(burya=(3103.5,10,5209.5,-54,4,False),euracha=(3107.5,10,5213.5,95,4,False)); _g['보기']=(3099.5,10,5214.5)   # 브록이 커져 창고 어귀를 보고 섬
import copy as _c; G옛=_c.deepcopy(G)   # 37-9까지의 자리
from 새자리 import 떼기 as _떼
if (_p.Path(__file__).parent/'새자리.json').exists(): _떼(G)   # 37-12 한 사람 한 자리로 흩음
G0=_c.deepcopy(G)   # 새 몸에 맞춰 옮긴 자리는 자리39.json이 덮어씀
_q=_p.Path(__file__).parent/'자리39.json'
if _q.exists():
    _q=_j.loads(_q.read_text(encoding='utf8'))
    for _g in G:
        for _k,_v in _g['사람'].items():
            if _k in _q: _g['사람'][_k]=(*_q[_k][:4],_v[4],_v[5])
from 새대사 import 입히기 as _입, D as _D
if len(_D)==len(G): _입(G,M)   # 37-10 새 말투 대사
from 방랑자 import 더하기 as _더; _더(G,M)   # 37-13 방랑자무리 197~236
from 새벽녘안 import 더하기 as _안; _안(G,M)   # 39-0 새벽녘 건물 안 237~262(손님 13은 이름표·누르는 칸 없음)
if __name__=='__main__':
    import math
    for g in G:
        p=list(g['사람'].values())[0]
        for n,x,z,d in g['가리킴']:
            if x: a=math.degrees(math.atan2(x-p[0],-(z-p[2])))%360; print(g['번호'],n,'말:',d,'잰 방위',round(a),['북','북동','동','남동','남','남서','서','북서'][round(a/45)%8],round(math.hypot(x-p[0],z-p[2])),'칸')
        for b in g['말']: assert len(b['줄'])<=3; [print('  김',len(t),t) for w,t in b['줄'] if len(t)>45]
        assert len(g['혼잣말'])>=3; [print('  혼잣말 김',len(t),t) for q in g['혼잣말'] for w,t in q if len(t)>18]
