"""37-9 카드.py + 전원.py + 움직임.py → 데이터팩 bt_npc + 리소스팩. 몸은 부품마다 item_display(머리는 따로 사람을 봄). python 팩만들기.py <출력 폴더>
38-0 대화 = 머리 위 말풍선(s). 눌러야만 넘어가고, 읽는 사람이 있으면 혼잣말·다른 사람 클릭이 못 끼어듦. 이름(t)은 늘 그대로.
한 사람: b 밑(기준) / v 머리 뺀 부품 / h 머리 / t 이름·말풍선 / c 누르는 칸. 점수 #f 장면 번호(0~ 일, 100~ 쉼, 200~ 말) #m 남은 때 #g 하던 일"""
import json,math,pathlib,shutil,sys,zipfile,io as _io,zlib; import numpy as np; from PIL import Image; from multiprocessing import Pool
from 카드 import G,M; from 전원 import E; from 새인물2 import 짐승; from 움직임 import *
from 방랑자모습 import 탐; RQ=json.load(open('방랑자자리.json',encoding='utf8')); RIDER=set(탐.values())
WK=json.load(open('걷기39.json',encoding='utf8')); VER='bt_npc_r'+__import__('time').strftime('%m%d%H%M')   # 넣을 때마다 달라야 옛 몸이 치워짐
WALK='bittul jomul chagok kkingkking ppanhi sarak bureup dwicheok todak umul arong jabak taltal ssapssal heodung duribeon ttubeok jjallang ppeolppeol kkulleok jongjong malkkeum kkamkkam seueuk hilkkeum jjuppyeot ttobak edmon binggeul sikeun sobok bajjak hapum pokpok kollok giut burya wageul'.split()
BR=',brightness:{sky:15,block:15}'; PN={'밑':'base','몸':'body','머리':'head','aR':'ar','aL':'al','lR':'lr','lL':'ll','코':'trunk','꼬리':'tail','돌':'stone'}; U=.9375/16; S='bt_npc'
CALM={k:'갸웃' for k in 'arong jabak jeolttuk meolttung sorereu chikchik ppyongppyong todak'.split()}; NOTURN=set(json.load(open('안돌기39.json',encoding='utf8')))   # 든 것이 머리를 뚫는 동작 빼기 / 돌면 벽에 박히는 사람은 고개만
ways={v[0]:v for v in WK['길'].values()}; q=lambda s:json.dumps(s,ensure_ascii=False)
def f(v): v=round(float(v),4); return repr(v+0. if v else 0.)
vec=lambda a:'['+','.join(f(x)+'f' for x in a)+']'
def make(a):   # 한 사람의 몸·모형·장면
    k,beast=a; w=not beast and k in WALK
    if beast: fn,kw,sc=짐승[k]
    else: _,_,fn,kw,sc=E[k]
    kw=dict(kw)
    if w and fn.__name__=='human':
        j=dict(kw.get('관절',{})); j.update(lR=((0,0,1),(4,0,0)),lL=((0,0,1),(4,0,0)))
        if kw.get('자세') in('뛰기','걷기'): j.update(tor=(5,0,0),head=(0,0,0))
        kw['관절']=j
    b=merge(fn(**kw),w); sd=zlib.crc32(k.encode())%9973; O,A=models(b,'npc/'+(k if not beast else 'beast'+str(list(짐승).index(k)))); C=clips(b,sd,CALM.get(k)); H=b.height()*U*sc; b.F=None
    t=np.concatenate([np.hypot(abs(p['t'][0])+.4*p['h'][0],abs(p['t'][2])+.4*p['h'][2])[None] for p in b.L])*U*sc
    return k,dict(sc=sc,O={p:(m,s,J) for p,(m,s,J) in O.items()},A=A,C=C,H=H,r=float(np.percentile(t,85)),look=look(b) and not beast,J=b.J,meta=b.meta,b=b,walk=w,leg=(b.J['lL']['p'][1]*U*sc if 'lL' in b.J else .6),fn=fn.__name__)
def xf(B,fr):   # 장면 → 부품마다 (옮김, 회전), 부품 존재자의 자리 기준
    W=solve(B['b'],fr); o={}
    for p,(m,s,J) in B['O'].items():
        A,c=(W[p][1],W[p][0]+W[p][1]@(J-B['J'][p]['p'])) if p in W else (np.eye(3),J); e=B['ent'](p); o[p]=((c*U*B['sc']-e),quat(A))
    return o
def main():
    OUT=pathlib.Path(sys.argv[1]); D=OUT/'bt_npc'; F=D/'data/bt_npc/function'
    if D.exists(): shutil.rmtree(D)
    F.mkdir(parents=True); w=lambda n,L: ((F/f'{n}.mcfunction').parent.mkdir(parents=True,exist_ok=True),(F/f'{n}.mcfunction').write_text('\n'.join(L)+'\n',encoding='utf8',newline='\n'))
    j=lambda p,o:(p.parent.mkdir(parents=True,exist_ok=True),p.write_text(json.dumps(o,ensure_ascii=False,indent=1),encoding='utf8',newline='\n'))
    PG=[0,0]
    with Pool(7) as p: BB=dict(p.map(make,[(k,0) for g in G for k in g['사람']]+[(k,1) for k in 짐승],chunksize=6))
    j(D/'pack.mcmeta',{'pack':{'description':'BearTycoon 임시 NPC(배포본에는 넣지 않음)','min_format':[107,1],'max_format':[107,1]}}); j(D/'data/minecraft/tags/function/load.json',{'values':['bt_npc:load']}); j(D/'data/bt_npc/advancement/click.json',{'criteria':{'c':{'trigger':'minecraft:player_interacted_with_entity'}},'rewards':{'function':'bt_npc:click'}})
    def disp(p,tags):
        if p[0]=='b':
            _,b,x,y,z,s,yaw=p; n,_,st=b.partition('['); pr=''
            if st: pr=',Properties:{'+','.join(f'{k}:"{v}"' for k,v in (a.split('=') for a in st[:-1].split(',')))+'}'
            return f'summon block_display {f(x)} {f(y)} {f(z)} {{Tags:{tags},block_state:{{Name:"minecraft:{n}"{pr}}}{BR if n in("torch","campfire","lantern") else ""},transformation:{{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[{f(s[0])}f,{f(s[1])}f,{f(s[2])}f]}}}}'
        _,it,x,y,z,s,yaw,lie=p; r='[0.70710677f,0f,0f,0.70710677f]' if lie else '[0f,0f,0f,1f]'
        return f'summon item_display {f(x)} {f(y)} {f(z)} {{Tags:{tags},Rotation:[{f(yaw)}f,0f],item:{{id:"{it}",count:1}},item_display:"fixed",transformation:{{translation:[0f,0f,0f],left_rotation:{r},right_rotation:[0f,0f,0f,1f],scale:[{f(s)}f,{f(s)}f,{f(s)}f]}}}}'
    order=[]; 
    for g in G: order.append(g)
    vs=list(dict.fromkeys(g['마을'] for g in G)); order=sorted(order,key=lambda g:vs.index(g['마을'])); 
    load=['scoreboard objectives add bt_npc dummy','scoreboard objectives remove bt_npc_p','tag @a remove bt_npc_now']; tick=['schedule function bt_npc:tick 2t replace',f'scoreboard players add #c {S} 1',f'execute if score #c {S} matches 10.. run scoreboard players set #c {S} 0',f'execute if score #c {S} matches 0 run kill @e[tag=bt_npc,tag=!{VER}]']; hit=['data remove entity @s interaction']; ST={}
    w('look',['rotate @s facing entity @p[tag=bt_npc_lk] eyes','execute at @s if entity @s[x_rotation=32..90] run rotate @s ~ 32','execute at @s if entity @s[x_rotation=-90..-36] run rotate @s ~ -36'])
    NEAR='distance=..32'; BG=0xF2FFF6E1-(1<<32)
    for g in G:
        n=g['번호']; gt=f'bt_npc_g{n}'; P={k:v for k,v in g['사람'].items()}; c=list(P.values())[0]; ctr=f'{f(c[0])} {f(c[1])} {f(c[2])}'; sp=[f'kill @e[tag={gt}]']; cnt=0; T=lambda *a:'['+','.join(q(t) for t in('bt_npc',VER,gt)+a)+']'; extra=g.get('짐승') or {144:['짐매머드'],145:['아기매머드']}.get(n,[]); PP=[(k,k,v,0) for k,v in P.items()]+[(e_,'beast'+str(list(짐승).index(e_)),(*(WK['짐승'].get(e_) or RQ['탈것'][e_]),0,False),1) for e_ in extra]
        near_=[]; mv=[]
        for k,id_,v,beast in PP:
            B=BB[k]; x,y,z,yaw=v[:4]; sc,H=B['sc'],B['H']; y0=y-(B['meta'].get('seat',0)*U*sc if v[5] else 0); off=np.array([0,min(max(.4,.45*H),2.2),0]); hj=B['J']['머리']['p']*U*sc if B['look'] else None
            B['ent']=lambda p,hj=hj,off=off: hj if p=='머리' and hj is not None else off
            tr=B['fn'] not in('mammoth',) and not beast and k not in RIDER and M[k]['돌아봄'] and not B['meta'].get('앉') and '돌' not in B['O'] and not B['meta'].get('누움') and not v[5] and not B['meta'].get('뜸') or B['walk']; ty=H+.32; tag=lambda p:f'bt_npc_p_{id_}_{PN[p]}'; r0=xf(B,{}); td=(6 if B['meta'].get('자세')=='뛰기' else 10) if B['walk'] else 8
            def pos(X,Z,yw,o): a=math.radians(yw); return X+o[0]*math.cos(a)-o[2]*math.sin(a),y0+o[1],Z+o[0]*math.sin(a)+o[2]*math.cos(a)
            for p,(m_,s_,J) in B['O'].items():
                X,Y,Z=pos(x,z,yaw,B['ent'](p)); t_,r_=r0[p]; hd=p=='머리' and B['look']; tg=T(tag(p),*(['bt_npc_h_'+id_] if hd else ['bt_npc_v_'+id_]),*(['bt_npc_b_'+id_] if p=='밑' else [])); sh=',shadow_radius:%sf,shadow_strength:.7f'%f(min(1.8,B['r']*.8)) if 0 else ''
                sp.append(f'summon item_display {f(X)} {f(Y)} {f(Z)} {{Tags:{tg},Rotation:[{f(yaw)}f,0f],teleport_duration:{td},item:{{id:"minecraft:stick",count:1,components:{{"minecraft:item_model":"bt_npc:npc/{id_}/{PN[p]}"}}}},item_display:"none"{sh},transformation:{{translation:{vec(t_)},left_rotation:{vec(r_)},right_rotation:[0f,0f,0f,1f],scale:{vec([s_*sc]*3)}}}}}'); cnt+=1
            assert '밑' in B['O'],(k,list(B['O']))
            if g.get('손님'):   # 이름 없는 손님: 혼잣말 말풍선만
                sp.append(f'summon text_display {f(x)} {f(y0+ty)} {f(z)} {{Tags:{T("bt_npc_s_"+id_)},text:"",billboard:"center",background:0,line_width:190,see_through:false,view_range:0.35f,teleport_duration:{td},brightness:{{sky:15,block:15}}}}'); cnt+=1
            elif not beast:
                sp.append(f'summon text_display {f(x)} {f(y0+ty)} {f(z)} {{Tags:{T("bt_npc_t_"+id_)},text:{{text:{q(M[k]["이름"])},color:"#ffe9b8"}},billboard:"center",background:0,line_width:190,see_through:false,view_range:0.4f,teleport_duration:{td},brightness:{{sky:15,block:15}}}}'); sp.append(f'summon text_display {f(x)} {f(y0+ty+.34)} {f(z)} {{Tags:{T("bt_npc_s_"+id_)},text:"",billboard:"center",background:0,line_width:190,see_through:false,view_range:0.35f,teleport_duration:{td},brightness:{{sky:15,block:15}}}}'); sp.append(f'summon interaction {f(x)} {f(y0)} {f(z)} {{Tags:{T("bt_npc_c","bt_npc_c_"+id_)},width:{f(min(3.6,max(.9,B["r"]*1.9)))}f,height:{f(max(.9,H))}f,response:true}}'); cnt+=3
            # 장면들
            sel=lambda p:f'@e[type=item_display,tag={tag(p)},{NEAR},limit=1]'; fdir=f'n/{id_}/'; sf=lambda a:f'#{a}_{id_} {S}'; last={}
            def frame(i,t,fr,nxt,mvto=None,extra=()):
                L=[]; o=xf(B,fr)
                if mvto:
                    X,Z,yw=mvto; e=pos(X,Z,yw,off); L.append(f'tp @e[type=item_display,tag=bt_npc_v_{id_},{NEAR}] {f(e[0])} {f(e[1])} {f(e[2])} {f(yw)} 0')
                    if B['look']: e=pos(X,Z,yw,hj); L.append(f'tp @e[type=item_display,tag=bt_npc_h_{id_},{NEAR},limit=1] {f(e[0])} {f(e[1])} {f(e[2])} {f(yw)} 0')
                    L.append(f'tp @e[type=text_display,tag=bt_npc_t_{id_},{NEAR},limit=1] {f(X)} {f(y0+ty)} {f(Z)}'); L.append(f'tp @e[type=text_display,tag=bt_npc_s_{id_},{NEAR},limit=1] {f(X)} {f(y0+ty+.34)} {f(Z)}'); L.append(f'tp @e[type=interaction,tag=bt_npc_c_{id_},{NEAR},limit=1] {f(X)} {f(y0)} {f(Z)}')
                for p,(t_,r_) in o.items():
                    if p=='돌': continue
                    L.append(f'data merge entity {sel(p)} {{start_interpolation:0,interpolation_duration:{t},transformation:{{translation:{vec(t_)},left_rotation:{vec(r_)}}}}}')
                L+=[f'scoreboard players set {sf("m")} {max(1,t//2)}',f'scoreboard players set {sf("f")} {nxt}',*extra]; w(fdir+f'i{i}',L)
            C=B['C']; ids=[]
            if B['walk']:
                _,L_,hd_,*_=ways[k]; L_=min(L_,12.); run=B['meta'].get('자세')=='뛰기'; A_=34 if run else 25 if B['fn']=='human' else 17; a=math.radians(hd_); dx,dz=-math.sin(a),math.cos(a); N=max(3,round(L_/(2*B['leg']*math.sin(math.radians(A_))))); 
                po=B['meta'].get('자세'); fr_=[a_ for a_,h_ in (('aR',B['meta'].get('R')),('aL',B['meta'].get('L'))) if not h_ and not B['meta'].get('두손') and po not in('팔짱','짐지기','안기','어깨짐','메기','허리손','한손허리','이고서기','긁적')]
                def stp(i): s=1 if i%2 else -1; return {'lR':(A_*s,0,0),'lL':(-A_*s,0,0),'몸':(2,4*s,0,.5*(i%2)),'머리':(-1,-3*s,0),**{a_:((-20 if a_=='aR' else 20)*s*(1. if B['fn']=='human' else .5),0,0) for a_ in fr_}}
                seq=[]; idle=C['일']; half=max(3,len(idle)//2); P0=(x,z,yaw); 
                for i,(t,fr) in enumerate(idle[:half]): seq.append((t,fr,P0 if i==0 else None))
                seq.append((td,{},(x,z,hd_)))
                for i in range(1,N+1): seq.append((td,stp(i),(x+dx*L_*i/N,z+dz*L_*i/N,hd_)))
                e=(x+dx*L_,z+dz*L_)
                for i,(t,fr) in enumerate(idle[half:] or idle[:2]): seq.append((t,fr,(*e,hd_) if i==0 else None))
                bk=(hd_+360)%360-180; seq.append((td,{},(*e,bk)))
                for i in range(1,N+1): seq.append((td,stp(i),(e[0]-dx*L_*i/N,e[1]-dz*L_*i/N,bk)))
                g.setdefault('길',{})[k]=(x,z,*e,N)
            else: seq=[(t,fr,None) for t,fr in C['일']]
            assert len(seq)<100
            for i,(t,fr,m_) in enumerate(seq): frame(i,t,fr,(i+1)%len(seq),m_); ids.append(i)
            if not beast:
                for i,(t,fr) in enumerate(C['쉼']): frame(100+i,t,fr,100+(i+1)%2); ids.append(100+i)
                back=[f'scoreboard players set {sf("f")} 100'] if tr else [f'scoreboard players operation {sf("f")} = {sf("g")}']
                for i,(t,fr) in enumerate(C['말']): frame(200+i,t,fr,200+(i+1)%4,None,() if i<3 else [f'scoreboard players remove {sf("k")} 1',*[f'execute if score {sf("k")} matches ..0 run '+b_ for b_ in back]]); ids.append(200+i)
            w(fdir+'go',[f'execute if score {sf("f")} matches {i} run return run function bt_npc:{fdir}i{i}' for i in ids]+[f'scoreboard players set {sf("f")} 0'])
            # 2틱마다: 가까우면 하던 일을 멈추고 몸을 돌림, 고개는 앞에 온 사람을 봄
            L=[]; rr=2.6+B['r'] if tr else 0
            if tr:
                L+=[f'execute store success score #z {S} positioned ~ ~{f(.3-off[1])} ~ if entity @a[distance=..{f(rr)},gamemode=!spectator]',f'execute if score #z {S} matches 1 if score {sf("f")} matches 0..99 run function bt_npc:{fdir}stop',f'execute if score #z {S} matches 0 if score {sf("f")} matches 100..199 run function bt_npc:{fdir}back']+([f'execute if score #z {S} matches 1 facing entity @p[gamemode=!spectator] feet rotated ~ 0 run function bt_npc:{fdir}face'] if k not in NOTURN else [])
                w(fdir+'stop',[f'scoreboard players operation {sf("g")} = {sf("f")}',f'scoreboard players set {sf("f")} 100']+([f'scoreboard players set {sf("m")} 0'] if not B['walk'] else []))
                turnto=lambda :[f'execute as @e[type=item_display,tag=bt_npc_v_{id_},distance=..3] run rotate @s ~ ~']+([f'execute positioned ~ ~{f(-off[1])} ~ positioned ^{f(hj[0])} ^{f(hj[1])} ^{f(hj[2])} run tp @e[type=item_display,tag=bt_npc_h_{id_},distance=..4,limit=1] ~ ~ ~'] if B['look'] else [])
                w(fdir+'face',turnto()); 
                if B['walk']: w(fdir+'back',[f'scoreboard players operation {sf("f")} = {sf("g")}'])
                else: w(fdir+'back',[f'scoreboard players operation {sf("f")} = {sf("g")}',f'execute rotated {f(yaw)} 0 run function bt_npc:{fdir}face'])
            if B['look']: L+=[f'execute store success score #y {S} positioned ^ ^ ^4 if entity @a[distance=..3.8,gamemode=!spectator]',f'execute if score #y {S} matches 1 positioned ^ ^ ^4 run tag @a[distance=..3.8,gamemode=!spectator,sort=nearest,limit=1] add bt_npc_lk',f'execute if score #y {S} matches 1 as @e[type=item_display,tag=bt_npc_h_{id_},distance=..4,limit=1] at @s run function bt_npc:look',f'execute if score #y {S} matches 1 run tag @a remove bt_npc_lk',f'execute if score #y {S} matches 0 if score {sf("h")} matches 1 rotated as @s as @e[type=item_display,tag=bt_npc_h_{id_},distance=..4,limit=1] run rotate @s ~ ~',f'scoreboard players operation {sf("h")} = #y {S}']
            L+=[f'scoreboard players remove {sf("m")} 1',f'execute if score {sf("m")} matches ..0 run function bt_npc:{fdir}go']; w(fdir+'t',L); mv.append(f'execute as @e[type=item_display,tag=bt_npc_b_{id_},{NEAR},limit=1] at @s run function bt_npc:{fdir}t')
            load+=[f'scoreboard players set {sf(a)} 0' for a in 'mghk']+[f'scoreboard players set {sf("f")} 0' if B['walk'] else f'execute store result score {sf("f")} run random value 0..{len(seq)-1}']; ST[k]=dict(부품=len(B['O']),장면=len(seq),무엇=C['무엇'],걷기=B['walk'],돌아봄=bool(tr) and k not in NOTURN,고개=B['look'],키=round(H,2))
        if g.get('무리') and g['소품']:   # 야영지 모닥불 연기: 길에서 멀리서도 보이게(깃대 대신)
            c_=g['소품'][0]; tick.append(f'execute if score #c {S} matches 0 if score #off {S} matches 0 positioned {f(c_[2]+.5)} {f(c_[3]+.9)} {f(c_[4]+.5)} if loaded ~ ~ ~ run particle minecraft:campfire_signal_smoke ~ ~ ~ 0 0.07 0 1 0 force @a[distance=..180]')
        if '동물' in g:
            e,x,y,z,yaw=g['동물']; sp.append(f'summon {e} {f(x)} {f(y)} {f(z)} {{Tags:{T()},NoAI:true,Silent:true,Invulnerable:true,PersistenceRequired:true,Tame:true,Variant:1027,DeathLootTable:"minecraft:empty",Rotation:[{f(yaw)}f,25f]}}'); sp.append(f'summon interaction {f(x)} {f(y)} {f(z)} {{Tags:{T("bt_npc_c")},width:1.5f,height:1.7f,response:true}}'); cnt+=2
        for p in g['소품']: sp.append(disp(p,T())); cnt+=1
        g['수']=cnt; w(f'g{n}/spawn',sp+[f'scoreboard players set #w{n} {S} 0',f'function bt_npc:g{n}/end'])
        w(f'g{n}/mv',mv); w(f'g{n}/count',[f'execute store result score #n{n} {S} if entity @e[tag={gt}]',f'execute if score #n{n} {S} matches {cnt} run return run scoreboard players set #w{n} {S} 0',f'scoreboard players add #w{n} {S} 1',f'execute if score #w{n} {S} matches 2.. run function bt_npc:g{n}/spawn'])
        w(f'g{n}/gone',[f'kill @e[tag={gt}]',f'scoreboard players set #v{n} {S} 0']); w(f'g{n}/near',[f'scoreboard players set #v{n} {S} 1',f'execute if score #c {S} matches 0 run function bt_npc:g{n}/count',f'execute if entity @a[distance=..44] run function bt_npc:g{n}/mv',f'execute if entity @a[distance=..26] run return run function bt_npc:g{n}/act',f'execute unless score #q{n} {S} matches 0 run function bt_npc:g{n}/end'])
        # ── 혼잣말: 말풍선에만. #q 0 쉼, 100~ 몇째 혼잣말 / #i 그 안의 순서 / #t 남은 때
        far=26 if g.get('길') else 12
        w(f'g{n}/act',[f'scoreboard players remove #t{n} {S} 1',f'execute if score #q{n} {S} matches 1..99 unless entity @a[tag=bt_npc_w{n},distance=..{far}] run return run function bt_npc:g{n}/end',f'execute if score #q{n} {S} matches 1..99 if score #t{n} {S} matches ..0 run return run function bt_npc:g{n}/end',f'execute if score #q{n} {S} matches 1..99 run return 0',f'execute if score #t{n} {S} matches ..0 if score #q{n} {S} matches 0 run return run function bt_npc:g{n}/bark',f'execute if score #t{n} {S} matches ..0 run function bt_npc:g{n}/next'])
        bk=g['혼잣말']; nx=[f'scoreboard players add #i{n} {S} 1']; bub=lambda o:f'@e[type=text_display,tag=bt_npc_s_{o},{NEAR},limit=1]'; ALL=sorted({who for L in bk for who,_ in L}|set(P)); num={k:h['번호'] for h in G for k in h['사람']}
        def motion(who,k_): s_=lambda a:f'#{a}_{who} {S}'; return [f'execute if score {s_("f")} matches 0..99 run scoreboard players operation {s_("g")} = {s_("f")}',f'scoreboard players set {s_("f")} 200',f'scoreboard players set {s_("m")} 0',f'scoreboard players set {s_("k")} {k_}']
        for bi,L in enumerate(bk):
            for i,(who,t) in enumerate(L,1):
                nx.append(f'execute if score #q{n} {S} matches {100+bi} if score #i{n} {S} matches {i} run return run function bt_npc:g{n}/s{100+bi}_{i}'); d=(44+int(2.6*len(t)))//2; X=[]
                if i==1:   # 다른 번호 사람과 주고받으면 그 사람 혼잣말은 쉼
                    for o in {num[a] for a,_ in L}-{n}: X+=[f'execute if score #q{o} {S} matches 1..99 run return run function bt_npc:g{n}/end',f'function bt_npc:g{o}/end',f'scoreboard players add #t{o} {S} 160']
                if i>1 and num[who]!=n: X.append(f'execute if score #q{num[who]} {S} matches 1..99 run return run function bt_npc:g{n}/end')
                X+=[f'data merge entity {bub(who)} {{text:{{text:{q(t)},color:"#f4f0e2"}},background:-1289411296}}',f'scoreboard players set #t{n} {S} {d}',*motion(who,1)]; w(f'g{n}/s{100+bi}_{i}',X)
        w(f'g{n}/next',nx+[f'function bt_npc:g{n}/end'])
        w(f'g{n}/end',[('' if o in P else f'execute unless score #q{num[o]} {S} matches 1..99 run ')+f'data merge entity {bub(o)} {{text:"",background:0}}' for o in ALL]+[f'tag @a[tag=bt_npc_w{n}] remove bt_npc_w{n}']+[f'scoreboard players set #q{n} {S} 0',f'scoreboard players set #i{n} {S} 0',f'execute store result score #t{n} {S} run random value 200..450'])   # 20~45초 쉼
        w(f'g{n}/bark',[f'execute store result score #r{n} {S} run random value 1..{len(bk)-1}',f'scoreboard players operation #l{n} {S} += #r{n} {S}',f'execute if score #l{n} {S} matches {len(bk)}.. run scoreboard players remove #l{n} {S} {len(bk)}',f'scoreboard players operation #q{n} {S} = #l{n} {S}',f'scoreboard players add #q{n} {S} 100',f'scoreboard players set #i{n} {S} 0',f'function bt_npc:g{n}/next'])
        # ── 대화: 말풍선 한 마디씩. #q 1~99 몇째 이야기 / #i 몇째 마디 / w 태그 = 읽는 사람 / #d 마지막으로 누른 때(누르고 있어도 안 넘어가게)
        load+=[f'scoreboard players set #{a}{n} {S} 0' for a in 'wqildv']+[f'scoreboard players set #a{n} {S} -1',f'tag @a remove bt_npc_w{n}']+[f'execute store result score #t{n} {S} run random value 20..400']
        tick+=[f'execute if score #off {S} matches 0 positioned {ctr} if loaded ~ ~ ~ if entity @a[distance=..64] run function bt_npc:g{n}/near',f'execute if score #c {S} matches 0 if score #v{n} {S} matches 1 positioned {ctr} unless entity @a[distance=..90] run function bt_npc:g{n}/gone']
        if g.get('손님'): continue
        (who,)=P; ask=g.get('물음'); 말=[dict(b) for b in g['말']]
        if ask:   # 길잡이: 첫 인사 뒤에 길 이야기, 그다음부터 다녀온 사람 → 가는 곳 → 다시 인사와 길 이야기를 돌아가며
            여,던,음=[[(who,t) for t in a] for _,a in ask]; assert len(말)==2; 말=[{**말[0],'줄':말[0]['줄']+여},dict(때='다녀온 사람',줄=던,있음=[],없음=[],줌=None),dict(때='가는 곳',줄=음,있음=[],없음=[],줌=None),{**말[1],'줄':말[1]['줄']+여}]
        clk=[]; stp=[f'scoreboard players add #i{n} {S} 1']
        for bi,b in enumerate(말,1):
            cond=''.join(f',tag=bt_npc_{t}' for t in b['있음'])+''.join(f',tag=!bt_npc_{t}' for t in b['없음']); setq=f'scoreboard players set #q{n} {S} {bi}'
            if ask and bi>1: clk.append(f'execute if score #a{n} {S} matches {bi-2} run {setq}')
            else: clk.append(f'execute if score #q{n} {S} matches 0 '+(f'if entity @s[{cond[1:]}] ' if cond else '')+f'run {setq}')
            for i,(_,t) in enumerate(b['줄'],1):
                stp.append(f'execute if score #q{n} {S} matches {bi} if score #i{n} {S} matches {i} run return run function bt_npc:g{n}/s{bi}_{i}'); PG[0]+=1; end=i==len(b['줄'])
                X=[f'data merge entity {bub(who)} {{text:[{{text:{q(t)},color:"#33291c"}}'+('' if end else ',{text:" ▼",color:"#b5762b"}')+f'],background:{BG}}}',f'execute at @s run playsound minecraft:entity.villager.ambient neutral @s ~ ~ ~ 0.35 {M[who]["목소리"]}',f'scoreboard players set #t{n} {S} 300',*motion(who,max(1,round(len(t)/14)))]
                if end and b.get('선물'): it,nm_,ct=b['선물']; X.append(f'execute if entity @s[tag=!bt_npc_{b["줌"]}] run give @s {it}[custom_name={{text:{q(nm_)},italic:false}}] {ct}')
                if end and b['줌']: X.append(f'tag @s add bt_npc_{b["줌"]}')
                w(f'g{n}/s{bi}_{i}',X)
        if ask:   # 처음 만난 사람이 아니면 돌아가며
            clk=[clk[0],f'execute unless score #q{n} {S} matches 0 run return 0',f'scoreboard players add #a{n} {S} 1',f'execute if score #a{n} {S} matches 3.. run scoreboard players set #a{n} {S} 0']+clk[1:]
        w(f'g{n}/pick',clk); w(f'g{n}/step',stp+[f'function bt_npc:g{n}/end'])
        w(f'g{n}/talk',[f'execute if score #q{n} {S} matches 1..99 if entity @s[tag=!bt_npc_w{n}] run return run title @s actionbar {{text:"지금은 다른 분과 이야기하고 있어요",color:"#ffe9b8"}}',
            f'execute if score #q{n} {S} matches 100.. run function bt_npc:g{n}/end',f'execute if score #q{n} {S} matches 0 run tag @a[tag=bt_npc_w{n}] remove bt_npc_w{n}',f'execute if score #q{n} {S} matches 0 run scoreboard players set #i{n} {S} 0',f'tag @s add bt_npc_w{n}',f'execute if score #q{n} {S} matches 0 run function bt_npc:g{n}/pick',f'function bt_npc:g{n}/step'])
        w(f'g{n}/click',[f'execute store result score #z {S} run time query gametime',f'scoreboard players operation #y {S} = #z {S}',f'scoreboard players operation #y {S} -= #d{n} {S}',f'scoreboard players operation #d{n} {S} = #z {S}',f'execute if score #y {S} matches 0..6 run return 0',f'execute as @a[tag=bt_npc_now,limit=1] at @s run function bt_npc:g{n}/talk'])
        hit.append(f'execute if entity @s[tag={gt}] run function bt_npc:g{n}/click')
    w('load',load+[f'scoreboard players set #off {S} 0','function bt_npc:tick']); w('tick',tick); w('hit',hit)
    w('click',['advancement revoke @s only bt_npc:click','tag @s add bt_npc_now','execute at @s as @e[type=minecraft:interaction,tag=bt_npc_c,distance=..12] if data entity @s interaction run function bt_npc:hit','tag @s remove bt_npc_now'])
    w('remove',['# NPC와 소품을 모두 치움(가까이 있어 불러온 곳만)',f'scoreboard players set #off {S} 1','kill @e[tag=bt_npc]']); w('on',[f'scoreboard players set #off {S} 0'])
    tags=sorted({b['줌'] for g in G for b in g['말'] if b['줌']}); w('reset',['# 처음 만난 것으로 되돌림']+[f'tag @s remove bt_npc_{t}' for t in tags])
    for i,g in enumerate(order,1): vw=WK['보기'].get(str(g['번호'])) or g['보기']; x,y,z=vw; a=list(g['사람'].values()); cx=sum(v[0] for v in a)/len(a); cz=sum(v[2] for v in a)/len(a); w(f'go/{g["번호"]}',[f'tp @s {x} {y} {z} facing {f(cx)} {f(a[0][1]+1.2)} {f(cz)}',f'scoreboard players set @s {S} {i}',f'title @s actionbar {{text:{q(str(i)+" / "+str(len(G))+"  "+g["마을"]+" · "+g["자리"])}}}'])
    w('next',['# 다음 자리로 이동(마을 순서)',f'scoreboard players add @s {S} 1',f'execute if score @s {S} matches {len(G)+1}.. run scoreboard players set @s {S} 1']+[f'execute if score @s {S} matches {i} run return run function bt_npc:go/{g["번호"]}' for i,g in enumerate(order,1)])
    R=OUT/'resources.zip'
    with zipfile.ZipFile(R,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('pack.mcmeta',json.dumps({'pack':{'description':'BearTycoon NPC 모습','min_format':[88,0],'max_format':[88,0]}},ensure_ascii=False)); A='assets/bt_npc/'
        for k,B in BB.items():
            id_=k if k not in 짐승 else 'beast'+str(list(짐승).index(k)); o=_io.BytesIO(); Image.fromarray(B['A'],'RGBA').quantize(256,method=Image.Quantize.FASTOCTREE).save(o,'PNG') if 0 else Image.fromarray(B['A'],'RGBA').save(o,'PNG',optimize=True); z.writestr(A+f'textures/item/npc/{id_}.png',o.getvalue())
            for p,(m,_,_) in B['O'].items(): z.writestr(A+f'models/item/npc/{id_}/{PN[p]}.json',json.dumps(m,separators=(',',':'))); z.writestr(A+f'items/npc/{id_}/{PN[p]}.json',json.dumps({'model':{'type':'minecraft:model','model':f'bt_npc:item/npc/{id_}/{PN[p]}'}}))
    json.dump(dict(사람=ST,수={g['번호']:g['수'] for g in G},길={k:v for g in G for k,v in g.get('길',{}).items()}),open(OUT/'셈.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
    print('대화 마디',PG[0],'파일',sum(1 for _ in D.rglob('*') if _.is_file()),'리소스팩',R.stat().st_size,'부품',sum(v['부품'] for v in ST.values()),'걷는 사람',sum(v['걷기'] for v in ST.values()),'고개',sum(v['고개'] for v in ST.values()),'돌아봄',sum(v['돌아봄'] for v in ST.values()),'그림 가장 큰 것',max(B['A'].shape[0] for B in BB.values()))
if __name__=='__main__': main()
