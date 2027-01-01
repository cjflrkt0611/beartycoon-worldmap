"""정본 상자 전체를 설계와 대조하고 가 볼 자리의 높이를 읽음. python 대조.py [들판|화산]"""
import sys,os; H44=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=['../39-0','../37-1']
from 놓기 import *; import 사람그림 as SG
화={'불탄숲':{'남쪽 들머리':(1586,1446),'웅덩이 옆':(1562,1432)},'묻힌집':{'남쪽':(724,1622),'밭 쪽 문 앞':(728,1601),'용암 줄기 서쪽':(656,1614)},'돌기둥':{'서쪽 들머리':(560,984),'못가':(580,994),'벼랑 꼭대기':(618,969),'뒤 비탈 밑':(655,945)}}
P={'물가':{'강가':(3488,2549),'다리 들머리':(3515,2526),'다리 끝':(3515,2553)},'과수':{'들머리':(3420,3692),'헛간 앞':(3487,3686),'우물 옆':(3486,3699)},'바위숲':{'빈터 아래':(2716,2682),'쓰러진 나무 서쪽':(2698,2645),'쓰러진 나무 뿌리 쪽':(2727,2645)}}
if '화산' in sys.argv: P=화
for k in P:
    d=np.load(H44+f'/본/_{k}.npz',allow_pickle=True); V=SG.GT.ids([str(q) for q in d['keys']])[d['V']]; O=[int(v) for v in d['O']]; n=V.shape; now=rdw(O[0],O[0]+n[2]-1,O[2],O[2]+n[1]-1,O[1],O[1]+n[0]-1); q=tuple(slice(0,min(a,b)) for a,b in zip(now.shape,n)); print(k,'상자',now[q].size,'설계와 다름',int((now[q]!=V[q]).sum()))
    for s,(x,z) in P[k].items():
        c=now[:,z-O[2],x-O[0]]; nm=[io.REG.names[int(i)] for i in c]; ps=lambda i:TT['air'][c[i]] or TT['plant'][c[i]]; y=[i+O[1] for i in range(1,len(c)-2) if ps(i) and ps(i+1) and not ps(i-1) and not TT['fluid'][c[i-1]]]; print('  ',s,x,z,[(v,nm[v-1-O[1]],nm[v-O[1]]) for v in y])
