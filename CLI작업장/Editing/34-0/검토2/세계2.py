from 공 import *
L=['별채언덕','둘레_북둑','둘레_동물가','둘레_서언덕','둘레_마무리','별채고침','다리밑흙','별채고침2','다리밑흙2']
b=(1600,1976,4400,4900,-35,95); O=(b[0],b[4],b[2]); X0,Y0,Z0=O
E_=lambda W:(TT['air']|TT['plant'])[W]
def three(): V=rdw(*b); M=put(V.copy(),O,L[:6:-1],'b'); A=put(M.copy(),O,L[6::-1],'b'); return A,M,V
def P(q): return [(int(a[2]+X0),int(a[0]+Y0),int(a[1]+Z0)) for a in q]
def top(W): s=~(E_(W)|TT['tree'][W]); s[-1]=False; return W.shape[0]-1-s[::-1].argmax(0)
RK=['stone','andesite','tuff','cobblestone','mossy_cobblestone','gravel','diorite']; SOIL=['dirt','grass_block','coarse_dirt','rooted_dirt','podzol']
NAT=SOIL+RK+['packed_mud','mud','granite','dripstone_block','deepslate','moss_block','smooth_basalt','sand','clay','calcite','coal_ore','iron_ore','copper_ore','muddy_mangrove_roots','moss_carpet']
