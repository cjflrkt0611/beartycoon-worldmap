"""벽 구실을 하는 땅(편하게 걸어 올라갈 수 없는 곳)에 걸친 자리 → 본/옮길것.json. python 벽자리.py"""
import json,os,math,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); S=np.load(H+'/본/가파름.npy'); J=lambda p:json.load(open(f'{H}/../{p}/자리.json',encoding='utf8'))
def 점(s): return [('곰',s['곰자리'])]*(s.get('모형') not in('lily','weed'))+[('보기',s['보기'])]+[(k,q) for k in('길','등','꽃','북') for q in s.get(k,[])]+([('고리',q) for q in s['고리']] if s['퍼즐']=='고리' else [])+[(k,s[k]) for k in('돌','가운데','그루터기','발판','앉는곳','서는자리','본','판') if k in s]
def 재(s): return max((int(S[int(q[2]),int(q[0])]),k) for k,q in 점(s))
if __name__=='__main__':
    옮=[]
    for p in('40-1','49-0','50-0'):
        for i,s in J(p).items():
            t,k=재(s); x,y,z=s['곰자리'][:3]; 한도=5 if s.get('지역') in('살랑꽃 화원',) else 4
            if t>한도: print(i,p,s.get('지역',''),s['퍼즐'],round(x),round(y),round(z),'가파름',t,k); p=='50-0' and 옮.append(i)
    json.dump(옮,open(H+'/본/옮길것.json','w')); print(len(옮),옮)
