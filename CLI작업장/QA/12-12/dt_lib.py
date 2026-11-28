r"""12-12 동작 시험 공통: 옛 판·새 판 시험 서버(sv_old, sv_new) 준비·구동·명령 넣기. 쓰는 곳은 QA\12-12 뿐."""
import os, sys, shutil, subprocess, time, re, json
from pathlib import Path
HERE = Path(__file__).resolve().parent; WS = HERE.parents[1]; ROOT = WS.parent
sys.path.insert(0, str(WS / 'Editing' / '12-8'))
import lib12 as L
from lib12 import io, np, World, storage, names, base, expected, world_keys, RG
BK = ROOT / 'output' / '월드정본' / 'BearTycoon_W07_건축배치_정본_20261128_2014'
PACKS = {'old': BK / 'datapacks' / 'bt_place', 'new': WS / 'Editing' / '08-0_설치팩' / 'bt_place'}
XMX = {'old': '5G', 'new': '2G'}
REGS = ['r.5.9', 'r.5.10', 'r.6.9', 'r.6.10']
def sv(name): return HERE / f'sv_{name}'
def use(name):
    """lib12의 서버 경로를 이 시험 서버로 돌림"""
    L.SRV = sv(name); L.WD = L.SRV / 'world'; L.LOG = L.SRV / 'out.log'; L.PACK = PACKS.get(name, PACKS['new'])
    return L.SRV
def snap(name, tag):
    d = HERE / 'snap' / f'{name}_{tag}'; d.mkdir(parents=True, exist_ok=True)
    for r in REGS: shutil.copy2(sv(name) / 'world' / RG / f'{r}.mca', d / f'{r}.mca')
    shutil.copy2(sv(name) / 'world' / 'data' / 'bt_place' / 'command_storage.dat', d / 'command_storage.dat')
    return d
class Snap:
    """스냅 폴더를 World처럼 읽음"""
    def __init__(self, d): self.w = World(d); self.w.rd = Path(d)
    def box(self, *a): return self.w.box(*a)
