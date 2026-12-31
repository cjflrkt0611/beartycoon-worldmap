"""카드2 끝에 더한 자리만 풀어 자리2.json 뒤에 붙임. python 새자리풀기.py"""
import json; import 자리풀기 as Z; from 카드2 import G2; from multiprocessing import Pool
if __name__=='__main__':
    L=json.load(open('자리2.json',encoding='utf8'))[:160]
    with Pool(4) as p: L+=p.map(Z.solve,range(160,len(G2)))
    json.dump(L,open('자리2.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
    for r in L[160:]: print(r)
