"""새벽녘 손댄 띠 안 '낮아진 칸' 무늬의 되풀이 간격(자기상관)."""
from 공통 import *
d=np.load(TMP/'새벽_땅.npz'); e=d['H1']-d['H0']; H0,H1=d['H0'],d['H1']
def ac(A,M):
    A=np.where(M,A-A[M].mean(),0); f=lambda P,Q:np.fft.irfft2(np.fft.rfft2(P,s=(2400,3000))*np.conj(np.fft.rfft2(Q,s=(2400,3000))),s=(2400,3000)); return f(A,A)/np.maximum(f(M.astype(float),M.astype(float)),1)/A[M].var()
hp=lambda H:H-ndi.gaussian_filter(H.astype(float),12)
band=ndi.binary_dilation(d['D'],iterations=6)&(H0>60)
for t,A in (('낮아짐 여부',(e<0).astype(float)),('전 높이 잔굴곡',np.clip(hp(H0),-4,4)),('후 높이 잔굴곡',np.clip(hp(H1),-4,4))):
    r=ac(A,band); print(t,'가로 1~32칸',[round(float(r[0,k]),2) for k in range(1,33)],'\n   세로',[round(float(r[k,0]),2) for k in range(1,33)],'\n  대각',[round(float(r[k,k]),2) for k in range(1,25)])
