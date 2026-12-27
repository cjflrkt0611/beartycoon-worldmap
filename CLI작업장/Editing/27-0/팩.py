"""피라미드 데이터팩 bt_pyramid: 왕의 방에 들어서면 증표(한 사람 한 번), 빛의 우물 안에서는 천천히 내려옴. 팩.py <놓을 데이터팩 폴더>"""
import sys,json; from pathlib import Path
def 만들기(D):
    D=Path(D); f=D/'data/bt_pyramid/function'; f.mkdir(parents=True,exist_ok=True); t=D/'data/minecraft/tags/function'; t.mkdir(parents=True,exist_ok=True)
    (D/'pack.mcmeta').write_text(json.dumps({'pack':{'description':'BearTycoon 큰 피라미드: 왕의 방 증표, 빛의 우물 천천히 내려오기','min_format':[107,1],'max_format':[107,1]}},ensure_ascii=False,indent=1),encoding='utf8')
    for n in('load','tick'): (t/f'{n}.json').write_text(json.dumps({'values':[f'bt_pyramid:{n}']}),encoding='utf8')
    W=lambda n,*l:(f/f'{n}.mcfunction').write_text('\n'.join(l)+'\n',encoding='utf8')
    W('load','scoreboard objectives add bt_pyr dummy')
    W('tick','# 빛의 우물(가운데 41×41, Y9~60) 안: 떨어져도 다치지 않게 천천히 내려옴','execute in minecraft:overworld as @a[x=4948,y=9,z=3473,dx=40,dy=52,dz=40,gamemode=!spectator] run effect give @s minecraft:slow_falling 1 0 true',
      '# 왕의 방에 들어선 사람: 증표 한 번','execute in minecraft:overworld as @a[x=4952,y=64,z=3477,dx=32,dy=14,dz=32,gamemode=!spectator] unless score @s bt_pyr matches 1.. at @s run function bt_pyramid:reward')
    W('reward','scoreboard players set @s bt_pyr 1','give @s minecraft:echo_shard[minecraft:item_name={"text":"큰 피라미드의 증표","color":"gold"},minecraft:lore=[{"text":"왕의 방에 닿은 이에게","color":"gray"}],minecraft:rarity="rare",minecraft:enchantment_glint_override=true,minecraft:custom_data={bt_seal:"pyramid"}] 1',
      'title @s times 10 60 20','title @s subtitle {"text":"큰 피라미드의 증표를 얻었습니다","color":"gray"}','title @s title {"text":"왕의 방","color":"gold"}','tellraw @s {"text":"가운데 구멍으로 뛰어내리면 천천히 내려가 처음 자리로 돌아갑니다.","color":"gray"}','playsound minecraft:block.amethyst_block.chime master @s ~ ~ ~ 1 0.8')
if __name__=='__main__': 만들기(sys.argv[1]); print('만듦',sys.argv[1])
