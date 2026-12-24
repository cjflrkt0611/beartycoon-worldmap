"""12/24 사용자 피드백·독립 검토 보정을 생성기에 한 번 적용"""
import re
def ed(f,L):
    t=open(f,encoding='utf8').read()
    for a,b in L: assert t.count(a)==1,(f,t.count(a),a[:80]); t=t.replace(a,b)
    open(f,'w',encoding='utf8',newline='\n').write(t)
q=open('사당퍼즐.py',encoding='utf8').read()
i=q.index("    o=[f'execute store result score #x bt_s run data get entity @s Pos[0]'"); j=q.index("c.W('core2',*core); return st\n# ───────── 12")
new='''    o=[f'execute store result score #x bt_s run data get entity @s Pos[0]','execute store result score #z bt_s run data get entity @s Pos[2]']; ix=['scoreboard players operation @s bt_ix = #x bt_s','scoreboard players operation @s bt_iz = #z bt_s']
    # 뛰어서 칸을 건너뛰지 못하게 이 사당에서는 점프를 막음(gm_back 에서 되돌림)
    c.W('feet2','attribute @s minecraft:jump_strength modifier add bt_shrine:j -1 add_multiplied_total','execute if entity @s[tag=bt_sl] run return 0',*o,f'execute unless block ~ ~-1 ~ minecraft:{ICE} run return run '+c.f('land'),c.f('dir'),*ix,'execute if score @s bt_dr matches 1.. run '+c.f('ride'))
    c.W('land',c.S('bt_dr',0),*ix)
    c.W('dir',c.S('bt_dr',0),f'execute if score #z bt_s > @s bt_iz run return run {c.S("bt_dr",1)}',f'execute if score #x bt_s > @s bt_ix run return run {c.S("bt_dr",2)}',f'execute if score #z bt_s < @s bt_iz run return run {c.S("bt_dr",3)}',f'execute if score #x bt_s < @s bt_ix run {c.S("bt_dr",4)}')
    # 보이지 않는 썰매(블록 표시 개체)에 태워 한 틱에 반 칸씩 움직임. 표시 개체는 화면에서 사이를 이어 그려 끊기지 않음. 앉은 만큼(.6) 높여 눈높이는 그대로
    c.W('ride','tag @s add bt_sl','execute store result score @s bt_p run scoreboard players add #sled bt_s 1','summon minecraft:block_display ~ ~.6 ~ {Tags:["sl11","nw"],teleport_duration:2,block_state:{Name:"minecraft:air"}}',*[f'scoreboard players operation @e[type=minecraft:block_display,tag=nw,distance=..2] {v} = @s {v}' for v in('bt_dr','bt_p')],'scoreboard players set @e[type=minecraft:block_display,tag=nw,distance=..2] bt_v -2','ride @s mount @e[type=minecraft:block_display,tag=nw,distance=..2,limit=1]','tag @e[type=minecraft:block_display,tag=nw,distance=..2] remove nw','playsound minecraft:item.trident.riptide_1 block @s ~ ~ ~ .25 1.6')
    core.append('execute as @e[type=minecraft:block_display,tag=sl11,distance=..115] at @s run '+c.f('sled'))
    c.W('sled','scoreboard players set #ok bt_s 0','execute on passengers run scoreboard players set #ok bt_s 1','# 웅크려 내리면 다시 태움','execute if score #ok bt_s matches 0 run '+c.f('again'),'execute if score #ok bt_s matches 0 run return run kill @s','execute if score @s bt_dr matches 0 run return run '+c.f('rest'),'execute if score @s bt_v matches -2 run return run '+c.S('bt_v',-1),'execute if score @s bt_v matches -1 on passengers run title @s actionbar ""','execute if score @s bt_v matches -1 align xz run tp @s ~.5 ~ ~.5','execute if score @s bt_v matches -1 run return run '+c.S('bt_v',0),
        *[f'execute if score @s bt_v matches 1 if score @s bt_dr matches {d+1} run tp @s {n_(x/2)} ~ {n_(z/2)}' for d,(x,z) in enumerate(D4)],'execute if score @s bt_v matches 1 run return run '+c.S('bt_v',0),f'execute unless block ~ ~-1 ~ minecraft:{ICE} run return run '+c.f('stop'),*[f'execute if score @s bt_dr matches {d+1} if block ~{x} ~ ~{z} minecraft:air run return run '+c.f(f'go{d}') for d,(x,z) in enumerate(D4)],c.f('stop'))
    for d,(x,z) in enumerate(D4): c.W(f'go{d}',f'tp @s {n_(x/2)} ~ {n_(z/2)}',c.S('bt_v',1))
    c.W('again','scoreboard players operation #p bt_s = @s bt_p','tag @s add me','execute as '+c.A('distance=..12,tag=bt_sl')+' if score @s bt_p = #p bt_s run ride @s mount @e[type=minecraft:block_display,tag=me,distance=..1,limit=1]','tag @s remove me','execute on passengers run scoreboard players set #ok bt_s 1')
    c.W('stop',c.S('bt_dr',0),c.S('bt_v',0),'playsound minecraft:block.snow.place block @a[distance=..16] ~ ~ ~ .7 1')
    # 화면이 다 따라온 뒤(세 틱) 내려 줌
    c.W('rest','scoreboard players add @s bt_v 1','execute unless score @s bt_v matches 3.. run return 0','execute on passengers align xyz positioned ~.5 ~ ~.5 run '+c.f('off'),'kill @s')
    c.W('off','ride @s dismount','tp @s ~ ~ ~','tag @s remove bt_sl',*o,c.f('land')); '''
q=q[:i]+new+q[j:]; open('사당퍼즐.py','w',encoding='utf8',newline='\n').write(q)
ed('사당퍼즐.py',[
 ("'tag @e[tag=pusher,distance=..12] remove pusher','execute on target run tag @s add pusher',",""),
 ("f'execute on target run title @s actionbar '+c.tx('덩이 바로 뒤에","'title @a[tag=pusher] actionbar '+c.tx('덩이 바로 뒤에"),
 # 6
 ("core.append(c.reach(k,e-.2)); st.append(c.label(('색 발판","Zs=sorted(a+13+2*g for g in d['문']); GL=dict((a+13+2*g,GC[i]) for i,g in enumerate(d['문'])); core+=[f'execute if score @s bt_st matches {k} if block {pos(0,0,p)} minecraft:{GL[p]}_stained_glass if block {pos(0,0,q)} minecraft:{GL[q]}_stained_glass positioned {pos(-3,0,p+.4)} as {c.A(f\"dx=5,dy=3,dz={n_(q-p-.8)[1:]}\")} at @s run '+c.f(f'cut{k}') for u,p in enumerate(Zs) for q in Zs[u+1:]]; c.W(f'cut{k}',f'execute at {c.CORE} run tp @s {pos(0,0,a+1.5)} 0 0','title @s actionbar '+c.tx('문 사이에 갇혀 방 앞으로 돌아왔습니다','yellow'),'playsound minecraft:block.beacon.deactivate block @s ~ ~ ~ .5 1.4')\n        core.append(c.reach(k,e-.2,*[c.f(f'o{k}_{i}') for i in range(len(d['발판']))])); st.append(c.label(('색 발판"),
 # 8
 ("'execute if entity @s[tag=bt_air] run '+c.f('unlift'));","'execute if entity @s[tag=bt_air] run '+c.f('unlift'),'# 고리를 밟고 건너지 못하게: 발판 삼아 서면 떨어진 것으로 봄','execute if entity @s[y=0,dy=62] if predicate {condition:\"minecraft:entity_properties\",entity:\"this\",predicate:{\"minecraft:flags\":{is_on_ground:true}}} positioned ~ 64 ~ unless entity @e[type=minecraft:marker,tag=wd,distance=..2.9] run tag @s add bt_fall');"),
 ("판을 누르면 오른쪽으로 돌아갑니다","판을 누르면 왼쪽으로 돌아갑니다"),
 # 18
 ("for k in(1,2,3)]); c.W('core2',*core); return st+[f'scoreboard","for k in(1,2,3)]); c.W('feet2','attribute @s minecraft:entity_interaction_range modifier add bt_shrine:r 2 add_value'); c.W('core2',*core); return st+[f'scoreboard"),
 # 20
 ("c.W('fell',*[","c.W('fell','# 마지막으로 판을 밟은 사람이 떨어졌을 때만 처음으로','execute unless entity @s[tag=bt_last] run return 0','tag @s remove bt_last',*["),
 ("c.W('feet2',*[f'execute if score {c.CORE} bt_st matches {k} unless block","c.W('last',f'tag {c.A(\"distance=..60\")} remove bt_last','tag @s add bt_last'); c.W('feet2','execute unless block ~ ~-1 ~ minecraft:air if entity @e[type=minecraft:marker,tag=k20,distance=..0.95] run '+c.f('last'),*[f'execute if score {c.CORE} bt_st matches {k} unless block"),
])
ed('사당팩.py',[
 ("'tag @s remove bt_air','tag @s remove pusher')","'ride @s dismount',*[f'tag @s remove {t}' for t in('bt_air','pusher','bt_sl','bt_fall','bt_last')],'attribute @s minecraft:jump_strength modifier remove bt_shrine:j','attribute @s minecraft:entity_interaction_range modifier remove bt_shrine:r')"),
 ("w('q/click','data remove entity @s interaction','scoreboard players operation #old bt_s = @s bt_hd','scoreboard players operation @s bt_hd = #now bt_s','scoreboard players add @s bt_hd 6','execute if score #old bt_s > #now bt_s run return 0',","FAST=(5,9,10,14,18)          # 여러 번 돌리는 자리: 받아들인 뒤 세 틱만 쉼. 나머지는 누르고 있는 동안 한 번\n    w('q/click','# 누른 사람은 기록을 지우기 전에 알아냄','tag @a[tag=pusher] remove pusher','execute on target run tag @s add pusher','data remove entity @s interaction',*[f'execute if entity @s[tag=q{s}] if score @s bt_hd > #now bt_s run return 0' for s in doors if s in FAST],'scoreboard players operation #old bt_s = @s bt_hd','scoreboard players operation @s bt_hd = #now bt_s','scoreboard players add @s bt_hd 6',*[f'execute if entity @s[tag=q{s}] run scoreboard players remove @s bt_hd 3' for s in doors if s in FAST],'execute if score #old bt_s > #now bt_s run return 0',"),
 ("for i in range(1,len(rooms[s].st)+2)]),'# 닫힌","for i in range(1,len(rooms[s].st)+2)]),*([f'execute if entity @s[tag=bt_fall] at @s if score {CORE} bt_st matches {i} run return run '+fn(D+f'/f{i}') for i in(1,2)] if s==8 else []),'# 닫힌"),
 ("w(D+f'/f{i}',f'tp","w(D+f'/f{i}','tag @s remove bt_fall',f'tp"),
])
ed('입구쓰기.py',[
 ("if void[V[b-q,j,i]]: V[b-q,j,i]=d if q<3 else st","if b>=q and void[V[b-q,j,i]]: V[b-q,j,i]=d if q<3 else st"),
 ("'magma_block','clay')","'magma_block','clay','dirt_path')"),
 ("w=np.clip((28-rad)/8,0,1)","w=np.clip((34-rad)/14 if k in(12,17) else (28-rad)/8,0,1)"),
])
