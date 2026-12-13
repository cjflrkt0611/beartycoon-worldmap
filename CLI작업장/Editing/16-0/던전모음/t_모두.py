L=["say A 시작"]
for a in ["3648 2464 3727 2559","4400 3616 4471 3711","4496 896 4559 943","1808 4384 1863 4431","2880 1290 2935 1345","2928 4384 2983 4431"]: L.append("forceload add "+a)
L.append("#wait 15")
for n in (1,2,3,4,5,6,7): L.append(f"scoreboard players get #d{n}_new bt_dg")
for n in (1,2,3,4,5,6,7): L.append(f"function bt_dungeon:now{n}")
L+=["#wait 5","say B 끝","stop"]
open('서버3/in/01.txt','w',encoding='utf8').write('\n'.join(L)+'\n')
