"""22-1 독립검토 3: 의심 칸 둘레 단면 출력(읽기만)."""
import sys, pickle
from pathlib import Path
HERE=Path(__file__).parent; WS=HERE.parents[2]; sys.path.insert(0,str(WS/'Source'))
import b31_io as io, b94_lib as L
diff=pickle.load(open(HERE/'diff.pkl','rb'))
AB={'smooth_basalt':'B','gray_concrete':'G','tuff':'T','andesite':'A','dead_tube_coral_block':'C','light_gray_concrete':'L','air':'.','cave_air':'.','water':'~','gray_concrete_powder':'p','light_gray_concrete_powder':'q','gravel':'v','glass_pane':'|','stone':'s','dirt':'d','blackstone':'k','polished_tuff':'P'}
def sect(cx,cz,ys,r=4,base=None):
    V,(ox,oz)=L.read_box(cx-r,cz-r,cx+r,cz+r,base=base); k=io.REG.keys
    for y in ys:
        print(' y',y)
        for z in range(cz-r,cz+r+1):
            row=''
            for x in range(cx-r,cx+r+1):
                n=k[V[y+64,z-oz,x-ox]].split('[')[0].split(':')[-1]; c=AB.get(n,n[0].upper() if n else '?')
                row+=(c+('*' if (x,y,z) in diff else ' '))
            print('  z%d %s'%(z,row))
BK=WS/'백업/15-1/22-1_화산재_전/region'
for nm,(x,z,ys) in {'감시탑창':(1235,1270,range(115,119)),'곡물창고':(1002,1506,range(-12,-8)),'목욕탕':(859,1562,range(-19,-14))}.items():
    print('=====',nm,'후'); sect(x,z,ys,r=5 if nm!='목욕탕' else 7)
print('===== 목욕탕 전'); sect(859,1562,range(-19,-15),r=7,base=BK)
