"""플레이어 자리에 갑옷 거치대를 세운 시험용 팩을 만들고 명령 파일을 쓴다"""
import re,shutil,sys,pathlib; from 카드 import G
S=pathlib.Path(sys.argv[1]); T=S/'bt_npc_t'; shutil.rmtree(T,ignore_errors=True); shutil.copytree('팩/bt_npc',T/'bt_npc')
for f in (T/'bt_npc').rglob('*.mcfunction'):
    t=f.read_text(encoding='utf8'); t='\n'.join(('say 선물 '+l[-60:]) if l.startswith('give ') else l for l in t.split('\n') if 'playsound' not in l and not l.startswith('advancement'))
    t=re.sub(r'@a\[','@e[type=armor_stand,',t); t=re.sub(r'@a\b','@e[type=armor_stand]',t); t=t.replace('@p[','@e[type=armor_stand,sort=nearest,limit=1,').replace(',gamemode=!spectator',''); f.write_text(t,encoding='utf8',newline='\n')
L=['forceload add 0 0']
for g in G:
    x,y,z=g['보기']; L+=[f'forceload add {int(x)-20} {int(z)-20} {int(x)+20} {int(z)+20}']
L+=['#wait 4','summon armor_stand 0 -60 0 {Tags:["P"],NoGravity:true,Invulnerable:true}']
say=lambda n,k:f'data get entity @e[tag=bt_npc_t_{k},limit=1] text'
part=int(sys.argv[2]); order={0:[1,1,3,1,3,4,4,3],1:[4,2,2,5,5,6,6,6],2:[],3:[8,43,97,97],4:[118,120,166],5:[167,168,169,170]}[part]
for n in order:
    g=G[n-1]; x,y,z=g['보기']; ks=list(g['사람']); L+=[f'say === {n}',f'tp @e[tag=P] {x} {y} {z}','#wait 2.2',f'execute if entity @e[tag=bt_npc_g{n}]','tag @e[tag=P] add bt_npc_now']
    for i in range(4):
        L+=[f'execute as @e[tag=P] at @s run function bt_npc:g{n}/click','#wait 0.95']+[say(n,k) for k in ks]
    L+=['tag @e[tag=P] remove bt_npc_now']
if part==2:
    L+=['say === 모습','data get entity @e[tag=bt_npc_b_cheombeong,limit=1] Pos','data get entity @e[tag=bt_npc_b_ppodeuk,limit=1] Pos','say === 혼잣말','tp @e[tag=P] 3999 -7 2749','#wait 9']+[x for _ in range(12) for x in ('#wait 1',say(6,'cheombeong'),say(6,'pongdang'))]
    L+=['say === 떠나면 치움','tp @e[tag=P] 0 -60 0','#wait 4','execute if entity @e[tag=bt_npc]','execute if entity @e[type=item]','tag @e[tag=P] list']
pathlib.Path(S/f't{part}.txt').write_text('\n'.join(L),encoding='utf8')
