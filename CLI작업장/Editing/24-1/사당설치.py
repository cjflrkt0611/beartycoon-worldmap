"""정본용 사당 데이터팩을 만듦. 인자: 놓을 폴더(datapacks) [시험]  — 시험이면 마네킹을 사람으로 봄"""
import sys,pathlib; a=sys.argv[1:]; sys.argv=['x']; import 사당팩 as K, 입구쓰기 as I
def go(d,test=False): return K.만들기(pathlib.Path(d)/'bt_shrine',{k:tuple(I.자리(k)) for k in I.SITE},8,'@e[type=minecraft:mannequin]' if test else '@a',40 if test else 1200)
if __name__=='__main__': go(a[0],len(a)>1); [print(k,I.자리(k)) for k in I.SITE]
