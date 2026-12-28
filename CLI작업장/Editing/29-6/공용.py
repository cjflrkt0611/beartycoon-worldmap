"""29-6 진입로와 네 곳을 정본에 넣기: 시안을 상자별로 합치고(겹치는 칸은 뒤 것), 손질·검사하고, 목록을 만듦"""
import sys,os,json,time,collections; from pathlib import Path; H_=Path(__file__).resolve().parent; os.chdir(H_); sys.path[:0]=[str(H_.parent/q) for q in('29-0','28-0','26-0','28-0/검토')]
from 짓기 import *; from 마무리도구 import Nm,full,support,loose,connect,PLN; from 공통 import C,L; import 걷기 as K; import 상태검사 as SC; import 빛 as LI
AR=Path(os.environ.get('BT_AR') or L.AR); import 표 as TB; TB.FLO+=['short_dry_grass','tall_dry_grass','dead_bush','beetroots','sugar_cane','firefly_bush','sweet_berry_bush','sunflower','lilac','peony','rose_bush','cobweb']
# 이름: (x0,x1,z0,z1,y0,y1), 걷기 시작(x,y,z)
BX=dict(돌무지=(4872,5022,1878,1998,132,230),서끝=(1970,2190,870,2020,-40,130),남끝=(2050,3520,1880,2060,-40,130),호수=(2640,2960,1340,1700,-64,90),
 사막1=(4260,4700,2660,3140,-30,86),사막2=(4680,5100,2660,3140,-30,86),사막3=(5080,5620,2660,3230,-30,86),사막4=(4260,4700,3120,3620,-30,86),사막5=(4680,5270,3120,3860,-30,86),사막6=(5250,5620,3210,4070,-30,86),사막7=(4260,4700,3600,4070,-30,86),사막8=(4680,5270,3840,4070,-30,86),
 마을=(5040,5420,2920,3232,-30,86),골짜기=(4290,4510,3680,3900,-30,86),비탈=(4360,4600,2740,2940,-30,86),
 가운데1=(4740,5090,1520,2070,130,215),가운데2=(5080,5400,1520,2070,130,215),
 서=(4320,4700,1760,2130,100,230),북서=(4580,4860,1335,1650,100,230),북동=(5270,5590,1335,1720,100,230),남동=(5265,5600,1930,2310,100,230),남=(4870,5270,2080,2410,100,230),가운데=(4670,5430,1520,2070,100,300))
def box(b,which='전'):
    """정본 상자(읽기만), 한 번 읽으면 둠"""
    n='_'.join(map(str,b)); f=Path(f'검2/_바탕_{n}.npz')
    if not f.exists(): V=C.load_box(AR,*b); u,i=np.unique(V,return_inverse=True); np.savez(f,v=i.reshape(V.shape).astype(np.uint16),keys=np.array([io.REG.keys[q] for q in u]))
    d=np.load(f); return ids(d['keys'])[d['v']]
def key(c): return (c[:,0].astype(np.int64)<<32)|(c[:,2].astype(np.int64)<<12)|(c[:,1].astype(np.int64)+64)
def rdl(f): d=np.load(f); k=ids(d['keys']); return d['c'].astype(np.int32),k[d['b']],k[d['a']]
def inb(c,b): return (c[:,0]>=b[0])&(c[:,0]<b[1])&(c[:,2]>=b[2])&(c[:,2]<b[3])&(c[:,1]>=b[4])&(c[:,1]<b[5])
def wrl(f,c,b,a): m=b!=a; c,b,a=c[m],b[m],a[m]; u,i=np.unique(np.r_[b,a],return_inverse=True); n=len(b); np.savez(f,c=c.astype(np.int32),b=i[:n].astype(np.int32),a=i[n:].astype(np.int32),keys=np.array([io.REG.keys[q] for q in u]))
def view(b,lst):
    """정본 상자 A와 목록을 얹은 V"""
    A=box(b); V=A.copy(); c,_,a=rdl(lst); m=inb(c,b); c=c[m]; V[c[:,1]-b[4],c[:,2]-b[2],c[:,0]-b[0]]=a[m]; return A,V,(b[0],b[4],b[2])
def diff(A,V,O): y,z,x=np.nonzero(A!=V); return np.c_[x+O[0],y+O[1],z+O[2]].astype(np.int32),A[y,z,x],V[y,z,x]
def put(lst,b,A,V,O,out=None):
    """목록에서 이 상자 안을 새 결과로 바꿈"""
    c,o,a=rdl(lst); m=~inb(c,b); d=diff(A,V,O); wrl(out or lst,np.r_[c[m],d[0]],np.r_[o[m],d[1]],np.r_[a[m],d[2]])
