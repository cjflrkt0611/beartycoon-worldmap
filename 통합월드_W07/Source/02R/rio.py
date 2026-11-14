"""Palette-robust IO for W07 rework (based on ChatGPT terrain_io / W02 base)."""
import sys, json, zlib, struct, hashlib, pathlib
import numpy as np
ROOT=pathlib.Path('/mnt/user-data/uploads/베어타이쿤 월드맵')
sys.path[:0]=[str(ROOT/'통합월드_W02/Source'),str(ROOT/'통합월드_W01/Source')]
import base
from base import payload, parse, serialize, states, names, local, packed, key
from common import state
from audit_sources import NATURAL
class Pal(dict):
    def __missing__(self,k):
        d=json.loads(k); p=state(d['Name'],**d.get('Properties',{}))
        i=len(states); states.append(p); names.append(d['Name'].split(':')[-1]); self[k]=i
        return i
base.state_index=Pal(base.state_index)
state_index=base.state_index
def sid(name,**props):
    return state_index[key(state(name,**props))]
volumes=base.volumes
WORLD=pathlib.Path('/mnt/user-data/uploads/베어타이쿤 월드맵/통합월드_W07/Minecraft/BearTycoon_W07_6000/dimensions/minecraft/overworld/region')
def nat_ids():
    return np.array([n in NATURAL or n.endswith('_terracotta') for n in names])
def chunk(raw,i): return parse(zlib.decompress(payload(raw,i)))
def digest(a): return hashlib.sha256(a.tobytes()).hexdigest()
