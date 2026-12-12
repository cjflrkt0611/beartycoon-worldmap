G='execute if block 3690 25 2542 minecraft:cave_air run say GATE open\nexecute unless block 3690 25 2542 minecraft:cave_air run say GATE closed'
o=f'''say A 시작
forceload add 3648 2464 3727 2559
forceload add 4496 896 4559 943
#wait 12
scoreboard players get #d1_new bt_dg
scoreboard players get #d3_new bt_dg
scoreboard players get #d3_built bt_dg
data get block 3690 24 2549 Items
data get block 3687 24 2549 LootTable
data get block 4513 95 897 Items[0].id
data get block 4548 96 920 front_text.messages
data get block 3688 25 2518 front_text
{G}
summon armor_stand 3690 24 2525 {{Tags:["t"],NoGravity:1b,equipment:{{mainhand:{{id:"minecraft:echo_shard",count:1,components:{{"minecraft:custom_data":{{bt_shard:3b}}}}}}}}}}
execute if items entity @e[tag=t] weapon.* minecraft:echo_shard[minecraft:custom_data~{{bt_shard:3b}}] run say PRED ok3
execute if items entity @e[tag=t] weapon.* minecraft:echo_shard[minecraft:custom_data~{{bt_shard:4b}}] run say PRED bad4
execute as @e[tag=t] run function bt_dungeon:d1/crown
kill @e[tag=t]
function bt_dungeon:d1/altar_open
#wait 2
{G}
function bt_dungeon:now1
#wait 3
{G}
scoreboard players get #d1_gate bt_dg
execute if block 3690 26 2542 minecraft:gold_block run say GOLD back
execute if block 3690 27 2532 minecraft:cave_air run say CRYSTAL off
stop'''
open('서버2/in/01.txt','w',encoding='utf8').write(o+'\n')
