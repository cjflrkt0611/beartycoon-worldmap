"""카드.py → 데이터팩 bt_npc + 리소스팩. python 팩만들기.py <출력 폴더>"""
import json,pathlib,shutil,sys,zipfile
from 카드 import G,M
import 종족 as J; MO=json.load(open('모형/모형.json',encoding='utf8'))
def wear(k):   # 머리에 쓴 입체 모형 + 몸통 겉껍질·날개(리소스팩이 없으면 막대로 보임)
    X=MO[k]; a=''
    if X['모형']: a+=f',head:{{id:"minecraft:stick",count:1,components:{{"minecraft:item_model":"bt_npc:npc/{k}"}}}}'
    if X['껍질'] or X['날개']: a+=f',chest:{{id:"minecraft:stick",count:1,components:{{"minecraft:equippable":{{slot:"chest",asset_id:"bt_npc:npc/{k}"}}}}}}'
    return a
OUT=pathlib.Path(sys.argv[1]); D=OUT/'bt_npc'; F=D/'data/bt_npc/function'
if D.exists(): shutil.rmtree(D)
F.mkdir(parents=True); w=lambda n,L: ((F/f'{n}.mcfunction').parent.mkdir(parents=True,exist_ok=True),(F/f'{n}.mcfunction').write_text('\n'.join(L)+'\n',encoding='utf8',newline='\n'))
j=lambda p,o:(p.parent.mkdir(parents=True,exist_ok=True),p.write_text(json.dumps(o,ensure_ascii=False,indent=1),encoding='utf8',newline='\n'))
j(D/'pack.mcmeta',{'pack':{'description':'BearTycoon 임시 NPC(배포본에는 넣지 않음)','min_format':[107,1],'max_format':[107,1]}})
j(D/'data/minecraft/tags/function/load.json',{'values':['bt_npc:load']})
j(D/'data/bt_npc/advancement/click.json',{'criteria':{'c':{'trigger':'minecraft:player_interacted_with_entity'}},'rewards':{'function':'bt_npc:click'}})
q=lambda s:json.dumps(s,ensure_ascii=False); S='bt_npc'
def f(v): return repr(round(float(v),4))
def disp(p,tags):
    if p[0]=='b':
        _,b,x,y,z,s,yaw=p; n,_,st=b.partition('['); pr=''
        if st: pr=',Properties:{'+','.join(f'{k}:"{v}"' for k,v in (a.split('=') for a in st[:-1].split(',')))+'}'
        return f'summon block_display {f(x)} {f(y)} {f(z)} {{Tags:{tags},block_state:{{Name:"minecraft:{n}"{pr}}},transformation:{{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[{f(s[0])}f,{f(s[1])}f,{f(s[2])}f]}}}}'
    _,it,x,y,z,s,yaw,lie=p; r='[0.70710677f,0f,0f,0.70710677f]' if lie else '[0f,0f,0f,1f]'
    return f'summon item_display {f(x)} {f(y)} {f(z)} {{Tags:{tags},Rotation:[{f(yaw)}f,0f],item:{{id:"{it}",count:1}},item_display:"fixed",transformation:{{translation:[0f,0f,0f],left_rotation:{r},right_rotation:[0f,0f,0f,1f],scale:[{f(s)}f,{f(s)}f,{f(s)}f]}}}}'
load=['scoreboard objectives add bt_npc dummy','tag @a remove bt_npc_now']; tick=['schedule function bt_npc:tick 2t replace',f'scoreboard players add #c {S} 1',f'execute if score #c {S} matches 20.. run scoreboard players set #c {S} 0']; hit=['data remove entity @s interaction']; rem=['# 시범 NPC와 소품을 모두 치움(가까이 있어 불러온 곳만)']
for g in G:
    n=g['번호']; gt=f'bt_npc_g{n}'; P=g['사람']; c=list(P.values())[0]; ctr=f'{f(c[0])} {f(c[1])} {f(c[2])}'; sp=[f'kill @e[tag={gt}]']; cnt=0; T=lambda *a:'['+','.join(q(t) for t in ('bt_npc',gt)+a)+']'
    for k,(x,y,z,yaw,pit,sit) in P.items():
        m=M[k]; s=m['키']; man=f'profile:{{texture:"bt_npc:npc/{k}",model:"{"slim" if m["slim"] else "wide"}"}},immovable:true,hide_description:true,CustomName:{q(m["이름"])},CustomNameVisible:true,Invulnerable:true,Silent:true,Rotation:[{f(yaw)}f,{f(pit)}f],equipment:{{mainhand:{{id:"{m["손"]}",count:1}}{wear(k)}}},attributes:[{{id:"minecraft:scale",base:{f(s)}d}}]'
        if sit: sp.append(f'summon block_display {f(x)} {f(y)} {f(z)} {{Tags:{T()},Passengers:[{{id:"minecraft:mannequin",Tags:{T("bt_npc_b_"+k)},{man}}}]}}'); cnt+=1; base=y-.6*s
        else: sp.append(f'summon mannequin {f(x)} {f(y)} {f(z)} {{Tags:{T("bt_npc_b_"+k)},{man}}}'); base=y
        # 말풍선은 이름표 위
        sp.append(f'summon text_display {f(x)} {f(base+1.8*s+.85+max(0,J.top(k,MO[k]['모형'])-2)*.9375/16*s)} {f(z)} {{Tags:{T("bt_npc_t_"+k)},text:"",billboard:"center",background:0,line_width:190,see_through:false,view_range:0.6f,brightness:{{sky:15,block:15}}}}')
        sp.append(f'summon interaction {f(x)} {f(base)} {f(z)} {{Tags:{T("bt_npc_c")},width:1.1f,height:{f(1.95*s)}f,response:true}}'); cnt+=3
        g.setdefault('기준',{})[k]=base
    if '동물' in g:
        e,x,y,z,yaw=g['동물']; sp.append(f'summon {e} {f(x)} {f(y)} {f(z)} {{Tags:{T()},NoAI:true,Silent:true,Invulnerable:true,PersistenceRequired:true,Tame:true,Variant:1027,DeathLootTable:"minecraft:empty",Rotation:[{f(yaw)}f,25f]}}'); sp.append(f'summon interaction {f(x)} {f(y)} {f(z)} {{Tags:{T("bt_npc_c")},width:1.5f,height:1.7f,response:true}}'); cnt+=2
    for p in g['소품']: sp.append(disp(p,T())); cnt+=1
    w(f'g{n}/spawn',sp+[f'scoreboard players set #w{n} {S} 0',f'function bt_npc:g{n}/end'])
    near=[f'execute store result score #n{n} {S} if entity @e[tag={gt}]',f'execute if score #n{n} {S} matches {cnt} run scoreboard players set #w{n} {S} 0',f'execute unless score #n{n} {S} matches {cnt} run scoreboard players add #w{n} {S} 1',f'execute if score #w{n} {S} matches 15.. run function bt_npc:g{n}/spawn',f'execute if entity @a[distance=..26] run return run function bt_npc:g{n}/act',f'execute unless score #q{n} {S} matches 0 run function bt_npc:g{n}/end']; w(f'g{n}/near',near)
    act=[f'scoreboard players add #a{n} {S} 1',f'scoreboard players remove #t{n} {S} 1',f'execute if score #t{n} {S} matches ..0 if score #q{n} {S} matches 0 run function bt_npc:g{n}/bark',f'execute if score #t{n} {S} matches ..0 unless score #q{n} {S} matches 0 run function bt_npc:g{n}/next']
    for k,(x,y,z,yaw,pit,sit) in P.items():
        b=f'@e[tag=bt_npc_b_{k},limit=1]'
        if M[k]['돌아봄']: act+=[f'execute as {b} at @s if entity @p[distance=..5,gamemode=!spectator] anchored eyes run rotate @s facing entity @p[distance=..5,gamemode=!spectator] eyes',f'execute as {b} at @s unless entity @p[distance=..5,gamemode=!spectator] run rotate @s {f(yaw)} {f(pit)}']
        if M[k]['팔']: act.append(f'execute if score #c {S} matches 0..9 if score #q{n} {S} matches 0 as {b} at @s unless entity @p[distance=..5,gamemode=!spectator] if predicate {{"condition":"minecraft:random_chance","chance":0.2}} run swing @s')
    w(f'g{n}/act',act)
    nx=[f'scoreboard players add #i{n} {S} 1',f'scoreboard players set #a{n} {S} 0']; bk=g['혼잣말']
    def seq(qi,L,talk,last=()):
        for i,(who,t) in enumerate(L,1):
            nx.append(f'execute if score #q{n} {S} matches {qi} if score #i{n} {S} matches {i} run return run function bt_npc:g{n}/s{qi}_{i}'); X=[]
            for o in P:
                if o!=who: X.append(f'data merge entity @e[tag=bt_npc_t_{o},limit=1] {{text:"",background:0}}')
            X.append(f'data merge entity @e[tag=bt_npc_t_{who},limit=1] {{text:{{text:{q(t)},color:"{"white" if talk else "#d8d2c4"}"}},background:{-871296751 if talk else -1728053248}}}')
            X.append(f'scoreboard players set #t{n} {S} {(36+int(2.4*len(t)))//2}')
            if talk: X.append(f'execute at @e[tag=bt_npc_b_{who},limit=1] run playsound minecraft:entity.villager.ambient neutral @a[distance=..14] ~ ~1 ~ 0.35 {M[who]["목소리"]}')
            if talk and i==1 and not list(P.values())[0][5]: X.append(f'swing @e[tag=bt_npc_b_{who},limit=1]')
            if i==len(L): X+=list(last)
            w(f'g{n}/s{qi}_{i}',X)
    clk=[f'execute if score #q{n} {S} matches 1..99 if entity @a[tag=bt_npc_now,tag=!bt_npc_w{n}] run return 0',f'execute if score #q{n} {S} matches 1..99 if score #a{n} {S} matches ..7 run return 0',f'execute if score #q{n} {S} matches 1..99 run return run function bt_npc:g{n}/next',f'tag @a remove bt_npc_w{n}',f'tag @a[tag=bt_npc_now] add bt_npc_w{n}',f'scoreboard players set #i{n} {S} 0']
    for bi,b in enumerate(g['말'],1):
        cond=''.join(f',tag=bt_npc_{t}' for t in b['있음'])+''.join(f',tag=!bt_npc_{t}' for t in b['없음']); last=[]
        if b.get('선물'): it,nm,ct=b['선물']; last+=[f'give @a[tag=bt_npc_w{n}] {it}[custom_name={{text:{q(nm)},italic:false}}] {ct}']
        if b['줌']: last.append(f'tag @a[tag=bt_npc_w{n}] add bt_npc_{b["줌"]}')
        clk.append(f'execute if entity @a[tag=bt_npc_now{cond}] run return run function bt_npc:g{n}/talk{bi}'); w(f'g{n}/talk{bi}',[f'scoreboard players set #q{n} {S} {bi}',f'function bt_npc:g{n}/next']); seq(bi,b['줄'],True,last)
    for bi,L in enumerate(bk): seq(100+bi,L,False)
    w(f'g{n}/next',nx+[f'function bt_npc:g{n}/end']); w(f'g{n}/click',clk)
    w(f'g{n}/end',[f'data merge entity @e[tag=bt_npc_t_{k},limit=1] {{text:"",background:0}}' for k in P]+[f'scoreboard players set #q{n} {S} 0',f'scoreboard players set #i{n} {S} 0',f'execute store result score #t{n} {S} run random value 60..140',f'tag @a remove bt_npc_w{n}'])
    w(f'g{n}/bark',[f'execute store result score #r{n} {S} run random value 1..{len(bk)-1}',f'scoreboard players operation #l{n} {S} += #r{n} {S}',f'execute if score #l{n} {S} matches {len(bk)}.. run scoreboard players remove #l{n} {S} {len(bk)}',f'scoreboard players operation #q{n} {S} = #l{n} {S}',f'scoreboard players add #q{n} {S} 100',f'scoreboard players set #i{n} {S} 0',f'function bt_npc:g{n}/next'])
    load+=[f'scoreboard players set #{a}{n} {S} 0' for a in 'wqila']+[f'scoreboard players set #t{n} {S} 60',f'tag @a remove bt_npc_w{n}']
    tick+=[f'execute if score #off {S} matches 0 positioned {ctr} if loaded ~ ~ ~ if entity @a[distance=..64] run function bt_npc:g{n}/near',f'execute if score #c {S} matches 0 positioned {ctr} unless entity @a[distance=..90] run kill @e[tag={gt}]']
    hit.append(f'execute if entity @s[tag={gt}] run function bt_npc:g{n}/click')
w('load',load+[f'scoreboard players set #off {S} 0','function bt_npc:tick']); w('tick',tick); w('hit',hit)
w('click',['advancement revoke @s only bt_npc:click','tag @s add bt_npc_now','execute at @s as @e[type=minecraft:interaction,tag=bt_npc_c,distance=..9] if data entity @s interaction run function bt_npc:hit','tag @s remove bt_npc_now'])
w('remove',rem+[f'scoreboard players set #off {S} 1','kill @e[tag=bt_npc]']); w('on',[f'scoreboard players set #off {S} 0'])
tags=sorted({b['줌'] for g in G for b in g['말'] if b['줌']}); w('reset',['# 처음 만난 것으로 되돌림']+[f'tag @s remove bt_npc_{t}' for t in tags])
for g in G: x,y,z=g['보기']; a=list(g['사람'].values()); cx=sum(v[0] for v in a)/len(a); cz=sum(v[2] for v in a)/len(a); w(f'go/{g["번호"]}',[f'tp @s {x} {y} {z} facing {f(cx)} {f(a[0][1]+1.2)} {f(cz)}',f'scoreboard players set @s {S} {g["번호"]}',f'title @s actionbar {{text:{q(str(g["번호"])+" / "+str(len(G))+"  "+g["마을"]+" · "+g["자리"])}}}'])
w('next',['# 다음 자리로 이동',f'scoreboard players add @s {S} 1',f'execute if score @s {S} matches {len(G)+1}.. run scoreboard players set @s {S} 1']+[f'execute if score @s {S} matches {g["번호"]} run return run function bt_npc:go/{g["번호"]}' for g in G])
R=OUT/'resources.zip'
with zipfile.ZipFile(R,'w',zipfile.ZIP_DEFLATED) as z:
    z.writestr('pack.mcmeta',json.dumps({'pack':{'description':'BearTycoon 시범 NPC 모습','min_format':[88,0],'max_format':[88,0]}},ensure_ascii=False))
    A='assets/bt_npc/'; js=lambda p,o:z.writestr(A+p,json.dumps(o,ensure_ascii=False))
    for k in M:
        z.write(f'스킨/{k}.png',A+f'textures/npc/{k}.png'); X=MO[k]
        if X['모형']: z.write(f'모형/{k}_머리.png',A+f'textures/item/npc/{k}.png'); z.write(f'모형/{k}.json',A+f'models/item/npc/{k}.json'); js(f'items/npc/{k}.json',{'model':{'type':'minecraft:model','model':f'bt_npc:item/npc/{k}'}})
        ly={}
        for on,n,l in ((X['껍질'],'몸','humanoid'),(X['날개'],'날개','wings')):
            if on: z.write(f'모형/{k}_{n}.png',A+f'textures/entity/equipment/{l}/npc/{k}.png'); ly[l]=[{'texture':f'bt_npc:npc/{k}'}]
        if ly: js(f'equipment/npc/{k}.json',{'layers':ly})
print('파일',sum(1 for _ in D.rglob('*') if _.is_file()),R.stat().st_size)
