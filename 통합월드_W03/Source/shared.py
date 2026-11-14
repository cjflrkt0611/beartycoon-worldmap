from pathlib import Path
import sys, os
OUT3=Path(__file__).resolve().parents[1]
ROOT=OUT3.parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT/'통합월드_W02/Source'))
from base import *
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
W02=NEW
W03=OUT3/'Minecraft/BearTycoon_W03_6000'
Q=OUT3/'QA'; P=OUT3/'Preview'
def actual(k):return mmap(QA/'actual'/(k+'.npy'))
def qsave(n,x):save(Q/n,x)
def ease(x):
    t=np.clip(x,0,1);return t*t*(3-2*t)
@lru_cache(maxsize=12)
def raw(world,rx,rz):return (world/REG/f'r.{rx}.{rz}.mca').read_bytes()
def getroot(world,cx,cz):
    return parse(zlib.decompress(payload(raw(world,cx//32,cz//32),cz%32*32+cx%32)))

