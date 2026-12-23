"""23-1 독립 검토 공용(읽기만): 22-8 검토 lib 을 이번 백업·목록으로 바꿔 씀"""
import sys,json; from pathlib import Path
HERE=Path(__file__).resolve().parent; WS=HERE.parents[2]; sys.path[:0]=[str(WS/'Editing/22-8/검토')]
import lib; lib.BK=WS/'백업/15-1/23-1_로비단장_전/region'; lib.OUT=HERE
lib.LIST=[(d['x'],d['y'],d['z'],d['전'],d['후']) for d in json.load(open(WS/'Editing/23-1/단장_목록.json',encoding='utf8'))]
lib.NOS=[2,3,4,5,6,8,9,10,11,20]
from lib import *
E=lib.E; LIST=lib.LIST; NOS=lib.NOS; OUT=HERE
NAMES={n:E[n]['label'] for n in NOS}; lib.NAMES.update(NAMES)
