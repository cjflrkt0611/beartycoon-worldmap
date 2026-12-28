"""34-0 별채 다섯 목록을 쓰기 전 모습으로 읽는 공용. rdw = 처음 모습, rdnow = 지금 저장된 세계"""
from 공 import *
import 공 as _g
rdnow=_g.rdw; W5=['별채언덕','둘레_북둑','둘레_동물가','둘레_서언덕','둘레_마무리']
def rdw(*b): return put(rdnow(*b),(b[0],b[4],b[2]),W5[::-1],'b')
def isn(V,L): return np.isin(np.array(io.REG.names+['?']).astype(str),L)[V]
def ends(V,S): return np.array([n.endswith(S) for n in io.REG.names]+[False])[V]
SOIL=['dirt','grass_block','coarse_dirt','rooted_dirt','podzol','mud','moss_block','clay','muddy_mangrove_roots']; RK=['stone','andesite','tuff','cobblestone','mossy_cobblestone','gravel','diorite','deepslate','coal_ore','iron_ore','copper_ore','granite']; NATL=SOIL+RK+['dripstone_block','smooth_basalt','sand','calcite','packed_mud']
FP=np.array([[0,1,0],[1,0,1],[0,1,0]],bool); WOOD=('_log','_wood','_stem','_hyphae')
