r"""11-4 시험 명령 파일 만들기 → Editing/11-4/cmd_*.txt. python -I -X utf8 -B gen_cmds.py"""
import os
D = os.path.dirname(os.path.abspath(__file__))
FL = ['forceload add 3150 3370 3310 3530', 'forceload add 3072 3100 3230 3280', 'forceload add 3270 3080 3440 3250']


def inst(tag, x, y, z, yaw, sel, poll=60, ground=None):
    L = ['kill @e[tag=tester]', f'summon minecraft:armor_stand {x} {y} {z} {{Tags:["tester"],NoGravity:1b,Invulnerable:1b,Rotation:[{yaw}f,0f]}}', '#wait 1',
         f'execute as @e[tag=tester] at @s run function bt_place:sel/{sel}', '#wait 3']
    if ground:
        L += [f'scoreboard players set @e[tag=tester] bt_p {ground}', 'execute as @e[tag=tester] at @s run function bt_place:ground', '#wait 2']
    L += ['data get entity @e[type=minecraft:marker,tag=bt_anchor,limit=1] Pos', 'data get storage bt_place:s opt', 'time query gametime', f'say INSTALL_SENT_{tag}',
          'execute as @e[tag=tester] at @s run function bt_place:install', f'#poll {poll} IDLE{tag}', 'time query gametime',
          f'execute if entity @e[type=minecraft:item] run say ITEMS_PRESENT_{tag}', 'data get storage bt_place:s log[-1]'] + FL + \
         ['#wait 3', 'save-all flush', '#wait 5', f'say SAVED{tag}']
    return L


def undo(tag):
    return ['data get storage bt_place:s log[-1].label', f'say UNDO_SENT_{tag}', 'time query gametime', 'execute as @e[tag=tester,limit=1] at @s run function bt_place:undo',
            f'#poll 80 UIDLE{tag}', 'time query gametime', 'data get storage bt_place:s log', f'execute if entity @e[type=minecraft:item] run say ITEMS_PRESENT_U{tag}'] + FL + \
           ['#wait 3', 'save-all flush', '#wait 5', f'say USAVED{tag}']


files = {
    'cmd_hill': inst('H', 3232.5, 185, 3452.5, 180, 1055),                     # 기본값(가운데값) 그대로
    'cmd_cliff': inst('C', 3160.5, 185, 3207.5, 180, 1055),
    'cmd_water': inst('W', 3340.5, 185, 3150.5, 0, 1001),
    'cmd_undo_h': undo('H'), 'cmd_undo_c': undo('C'), 'cmd_undo_w': undo('W'),
    # 판 가드: 마지막 기록을 v:2로 바꿔 되돌리기 → 거부되어야(기록 수 그대로), 그다음 v:3으로 돌려 둠
    'cmd_vguard': ['data get storage bt_place:s log[-1].v', 'data modify storage bt_place:s log[-1].v set value 2', 'say VG_SENT',
                   'execute as @e[tag=tester,limit=1] at @s run function bt_place:undo', '#wait 3', 'data get storage bt_place:s log', 'say VG_DONE',
                   'data modify storage bt_place:s log[-1].v set value 3', 'data get storage bt_place:s log[-1].v'],
    'cmd_pyr': inst('P', 3328.5, 200, 3542.5, 180, 1023, poll=1500),
    'cmd_house_t': inst('T', 3232.5, 185, 3452.5, 180, 1055),
    # 예전 판(v2) 시간 비교: 자리 잡을 때 바닥 기본값이 없으므로 [바닥: 가운데](평균)를 누름
    'cmd_hill_v2': inst('H2', 3232.5, 185, 3452.5, 180, 1055, ground=33),
    'cmd_cliff_v2': inst('C2', 3160.5, 185, 3207.5, 180, 1055, ground=33),
    'cmd_pyr_v2': inst('P2', 3328.5, 200, 3542.5, 180, 1023, poll=200, ground=33),
}
files['cmd_pyr'] = inst('P', 3328.5, 200, 3542.5, 180, 1023, poll=1500)
for k, L in files.items():
    open(os.path.join(D, k + '.txt'), 'w', encoding='utf8').write('\n'.join(L) + '\n')
print('만듦', list(files))
