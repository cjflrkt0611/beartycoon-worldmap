from 도구 import *
def crust(V,O,A):
    """산 겉과 굴 사이 두께, 원래 굴·인공 블록과 부딪힘"""
    a=TT['air'][A]; s=~a; top=np.where(s.any(0),s.shape[0]-1-np.argmax(s[::-1],0),0); new=(V==AIR)&s; print('파낸 칸',int(new.sum())); art=TT['art'][A]&(V!=A); print('바뀐 인공 칸',int(art.sum()),collections.Counter(names(A)[art].tolist()).most_common(6)); y,z,x=np.nonzero(new); print('파낸 가장 높은 y',int(y.max()+O[1]),'가장 낮은 y',int(y.min()+O[1]))
