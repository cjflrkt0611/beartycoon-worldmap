"""독립 검토 공통: 정본(후)과 29-6 쓰기 전 백업(전)을 읽기만 함"""
import sys,os,time,json,collections; sys.dont_write_bytecode=True; from pathlib import Path
HERE=Path(__file__).resolve().parent; ED=HERE.parents[1]; WS=ED.parent; os.chdir(ED/'28-0'); sys.path[:0]=[str(WS/'Source'),str(ED/'28-0'),str(ED/'28-0/검토'),str(ED/'29-0')]; sys.path.append(str(ED/'26-0'))
import numpy as np; from scipy import ndimage as ND; from PIL import Image,ImageDraw,ImageFont
import importlib.util
def mod(n,p): s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
import b94_lib as L; from 그림도구 import *; import 그림도구 as T; import 공통 as G6; C=G6.C; io=C.io
HERE=Path(__file__).resolve().parent; AR=Path(L.AR); BK=WS/'백업/15-1/29-6_네곳_전/region'
def ld(w,x0,x1,z0,z1,y0,y1):
    """w: 전/후"""
    if w=='후': return C.load_box(AR,x0,x1,z0,z1,y0,y1)
    V=np.zeros((y1-y0,z1-z0,x1-x0),np.int32)
    for rz in range(z0>>9,((z1-1)>>9)+1):
        for rx in range(x0>>9,((x1-1)>>9)+1):
            d=BK if (BK/f'r.{rx}.{rz}.mca').exists() else AR; a,b=max(x0,rx*512),min(x1,rx*512+512); c,e=max(z0,rz*512),min(z1,rz*512+512); V[:,c-z0:e-z0,a-x0:b-x0]=C.load_box(d,a,b,c,e,y0,y1)
    return V
def tabn(f): return np.array([bool(f(n,p)) for n,p in zip(io.REG.names,io.REG.props)]+[False])
def names(): return np.array(io.REG.names+['?']).astype(str)


def diffs():
    d=np.load(HERE/'실제차이.npz'); nm=np.array([str(k).split('[')[0].split(':')[-1] for k in d['keys']]); return d['c'],nm[d['b']],nm[d['a']],d
AREA=dict(사막=(4210,5650,2680,4100),황혼=(1970,3470,800,2070),바람=(4320,5700,1300,2420))
