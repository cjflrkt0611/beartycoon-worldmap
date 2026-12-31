"""찾는 방법 네 가지 시제품 데이터팩(bt_hide). 사람마다 따로 세고(발전 과제), 한 사람이 찾아도 다른 사람 몫은 남음. python 시제품.py <팩 폴더> <x> <y> <z>"""
import sys,json,pathlib
def 만들기(O,X,Y,Z):
    O=pathlib.Path(O); F=O/'data/bt_hide/function'; A=O/'data/bt_hide/advancement'; n=0
    def w(p,t): p.parent.mkdir(parents=True,exist_ok=True); p.write_text(t if isinstance(t,str) else json.dumps(t,ensure_ascii=False),encoding='utf8')
    fn=lambda k,*L: w(F/f'{k}.mcfunction','\n'.join(L)+'\n')
    w(O/'pack.mcmeta',dict(pack=dict(description='숨은 친구 시제품',min_format=[107,1],max_format=[107,1])))
    w(O/'data/minecraft/tags/function/load.json',dict(values=['bt_hide:load'])); w(O/'data/minecraft/tags/function/tick.json',dict(values=['bt_hide:tick']))
    w(O/'data/bt_hide/predicate/sneak.json',dict(condition='minecraft:entity_properties',entity='this',predicate=dict(flags=dict(is_sneaking=True))))
    w(A/'click.json',dict(criteria=dict(c=dict(trigger='minecraft:player_interacted_with_entity')),rewards=dict(function='bt_hide:click')))
    자리=[('톡',(0,0)),('살금',(24,0)),('졸졸',(48,0)),('하나만',(72,0))]
    for i,(t,_) in enumerate(자리,1): w(A/f's{i}.json',dict(criteria=dict(c=dict(trigger='minecraft:impossible'))))
    fn('load','scoreboard objectives add bt_hide_n dummy','scoreboard objectives add bt_hide_t dummy','scoreboard objectives add bt_hide_i dummy','scoreboard objectives add bt_hide_r dummy','scoreboard objectives add bt_hide_w dummy','kill @e[tag=bt_hide]')
    on=[]; tk=[]
    for i,(t,(dx,dz)) in enumerate(자리,1):
        x,y,z=X+dx+.5,Y,Z+dz+.5; sp=[]
        for j in range(5 if t=='하나만' else 1):
            tag=f'["bt_hide","bt_hide_{i}","bt_hide_%s"'+(f',"bt_hide_j{j}"' if t=='하나만' else '')+']'
            sp+=[f'summon item_display {x+j*2} {y+.5} {z} {{Tags:{tag%"m"},teleport_duration:6,item:{{id:"minecraft:bundle",count:1}}}}',f'summon interaction {x+j*2} {y} {z} {{Tags:{tag%"c"},width:1.1f,height:1.2f,response:1b}}']
        fn(f's{i}/on',*sp,f'scoreboard players set @e[tag=bt_hide_{i}] bt_hide_t 0',f'scoreboard players set @e[tag=bt_hide_{i}] bt_hide_i {i}',*([f'function bt_hide:s{i}/mix'] if t=='하나만' else []))
        on+=[f'execute positioned {x} {y} {z} if loaded ~ ~ ~ if entity @a[distance=..40] unless entity @e[tag=bt_hide_{i},distance=..30] run function bt_hide:s{i}/on',f'execute positioned {x} {y} {z} if loaded ~ ~ ~ unless entity @a[distance=..48] run kill @e[tag=bt_hide_{i}]']
        # 찾음: 누른 사람으로 실행. 처음이면 +1, 아니면 인사만
        fn(f's{i}/found',f'execute if entity @s[advancements={{bt_hide:s{i}=true}}] run return run title @s actionbar "또 왔네!"',f'advancement grant @s only bt_hide:s{i}','scoreboard players add @s bt_hide_n 1','title @s actionbar ["숨은 친구 ",{"score":{"name":"@s","objective":"bt_hide_n"}},"마리째"]','playsound minecraft:entity.allay.ambient_with_item neutral @s ~ ~ ~ 1 1.4','particle minecraft:happy_villager ~ ~1 ~ 0.4 0.4 0.4 0 12 normal @s')
        c=f'@e[tag=bt_hide_{i},distance=..60]'
        if t=='톡': fn(f's{i}/hit',f'function bt_hide:s{i}/found')
        if t=='살금':   # 서서 다가오면 숨고 5초 뒤 다시 나옴. 웅크리고 가야 만남
            tk+=[f'execute as @e[type=interaction,tag=bt_hide_{i},scores={{bt_hide_t=0}}] at @s as @a[distance=..5,advancements={{bt_hide:s{i}=false}}] unless predicate bt_hide:sneak run function bt_hide:s{i}/shy',f'execute as {c.replace(",distance=..60","")} if score @s bt_hide_t matches 1.. run scoreboard players remove @s bt_hide_t 1',f'execute as @e[type=item_display,tag=bt_hide_{i},tag=bt_hide_low,scores={{bt_hide_t=0}}] at @s run function bt_hide:s{i}/back']
            fn(f's{i}/shy',f'scoreboard players set {c} bt_hide_t 60',f'execute as @e[type=item_display,tag=bt_hide_{i},tag=!bt_hide_low,distance=..60] at @s run tp @s ~ ~-1.6 ~',f'tag @e[type=item_display,tag=bt_hide_{i},distance=..60] add bt_hide_low','title @s actionbar "후다닥! 놀라서 숨어 버렸다"')
            fn(f's{i}/back','tp @s ~ ~1.6 ~','tag @s remove bt_hide_low')
            fn(f's{i}/hit',f'execute if score @e[type=interaction,tag=bt_hide_{i},limit=1] bt_hide_t matches 1.. run return 0',f'execute if predicate bt_hide:sneak run function bt_hide:s{i}/found')
        if t=='졸졸':   # 누르면 달아남. 10초 안에 다음 자리로 따라가기를 세 번
            P=[(0,0),(5,3),(9,-2),(4,-6)]; tpj=lambda k:[f'tp @e[type=item_display,tag=bt_hide_{i}] {x+P[k][0]} {y+.5} {z+P[k][1]}',f'tp @e[type=interaction,tag=bt_hide_{i}] {x+P[k][0]} {y} {z+P[k][1]}']
            fn(f's{i}/hit',f'execute if entity @s[advancements={{bt_hide:s{i}=true}}] run return run function bt_hide:s{i}/found',f'execute if score #t{i} bt_hide_t matches 1.. run return run title @s actionbar "지금은 다른 사람과 노는 중이에요"',f'scoreboard players add #g{i} bt_hide_r 1',f'scoreboard players operation @s bt_hide_r = #g{i} bt_hide_r',f'scoreboard players set #k{i} bt_hide_t 1',f'scoreboard players set #t{i} bt_hide_t 200',*tpj(1),'title @s actionbar "잡아 봐라~!"')
            tk+=[f'execute if score #t{i} bt_hide_t matches 1.. run function bt_hide:s{i}/run']
            fn(f's{i}/run',f'scoreboard players remove #t{i} bt_hide_t 1',f'tag @a[tag=bt_hide_r{i}] remove bt_hide_r{i}',f'execute as @a if score @s bt_hide_r = #g{i} bt_hide_r run tag @s add bt_hide_r{i}',   # 이번 판 번호를 가진 사람만: 끊고 나갔다 온 옛 표식은 무효
              f'execute if score #t{i} bt_hide_t matches 0 run return run function bt_hide:s{i}/end',f'execute unless entity @a[tag=bt_hide_r{i}] run return run function bt_hide:s{i}/end',f'execute as @e[type=interaction,tag=bt_hide_{i}] at @s if entity @a[tag=bt_hide_r{i},distance=..2.5] run function bt_hide:s{i}/next')
            fn(f's{i}/next',f'scoreboard players set #t{i} bt_hide_t 200',f'scoreboard players add #k{i} bt_hide_t 1',*[f'execute if score #k{i} bt_hide_t matches {k} run {c_}' for k in(2,3) for c_ in tpj(k)],f'execute if score #k{i} bt_hide_t matches 4.. as @a[tag=bt_hide_r{i},distance=..40] at @s run function bt_hide:s{i}/found',f'execute if score #k{i} bt_hide_t matches 4.. run function bt_hide:s{i}/end')
            fn(f's{i}/end',f'scoreboard players set #t{i} bt_hide_t 0',f'tag @a[tag=bt_hide_r{i}] remove bt_hide_r{i}',*tpj(0))
        if t=='하나만':   # 다섯 보따리 가운데 가끔 꿈틀하는 하나만 진짜. 맞히면 섞이고, 틀리면 그 사람만 3초 쉼
            fn(f's{i}/mix',f'tag @e[tag=bt_hide_{i}] remove bt_hide_real',f'execute store result score #r{i} bt_hide_t run random value 0..4',*[f'execute if score #r{i} bt_hide_t matches {j} run tag @e[tag=bt_hide_{i},tag=bt_hide_j{j}] add bt_hide_real' for j in range(5)])
            fn(f's{i}/hit',f'execute if entity @s[advancements={{bt_hide:s{i}=true}}] run return run function bt_hide:s{i}/found','execute store result score #now bt_hide_w run time query gametime','execute if score @s bt_hide_w > #now bt_hide_w run return 0',f'execute if entity @e[type=interaction,tag=bt_hide_hit,tag=bt_hide_real,distance=..8] run return run function bt_hide:s{i}/win',f'title @s actionbar "그냥 짐이었다… 잠깐 쉬었다가 다시"',f'execute store result score @s bt_hide_w run time query gametime','scoreboard players add @s bt_hide_w 60')
            fn(f's{i}/win',f'function bt_hide:s{i}/found',f'function bt_hide:s{i}/mix')
            tk+=[f'execute if predicate {{condition:"minecraft:random_chance",chance:0.02}} as @e[type=item_display,tag=bt_hide_{i},tag=bt_hide_real] at @s run rotate @s ~35 ~']
    fn('scan',*on,'schedule function bt_hide:scan 1s'); fn('tick',*tk)
    with open(F/'load.mcfunction','a',encoding='utf8') as f: f.write('function bt_hide:scan\n')
    fn('click','advancement revoke @s only bt_hide:click','tag @s add bt_hide_now','execute at @s as @e[type=minecraft:interaction,tag=bt_hide_c,distance=..8] if data entity @s interaction run function bt_hide:hit','tag @s remove bt_hide_now')
    fn('hit','data remove entity @s interaction','tag @s add bt_hide_hit',*[f'execute if entity @s[tag=bt_hide_{i}] as @a[tag=bt_hide_now,limit=1] at @s run function bt_hide:s{i}/hit' for i in range(1,5)],'tag @s remove bt_hide_hit')
    return 자리
if __name__=='__main__': print(만들기(sys.argv[1],*map(int,sys.argv[2:5])))
