"""입구를 놓기 전 땅(지금 정본 + 24-1_사당입구35_전 백업으로 되돌린 44리전)을 %TEMP%/rev43/원본 에 모음. 다시 만들 때는 늘 여기서 읽음"""
import sys,os,shutil; from pathlib import Path; W=Path(__file__).resolve().parents[2]; sys.path.insert(0,str(W/'Source')); import b94_lib as L
D=Path(os.environ['TEMP'])/'rev43/원본'; B=W/'백업/15-1/24-1_사당입구35_전/region'
if __name__=='__main__':
    D.mkdir(parents=True,exist_ok=True); n=0
    for p in L.AR.glob('r.*.mca'): q=B/p.name; shutil.copy2(q if q.exists() else p,D); n+=q.exists()
    print('리전',len(list(D.iterdir())),'백업에서',n)
