"""이미 정한 자리: 언덕(40-1, 1~24번 가운데 언덕남김.json 의 12마리, 1/2 사용자)과 꾸민 곳(49-0, 25~56번). 번호는 그대로 둠"""
import json,os; _H=os.path.dirname(os.path.abspath(__file__)); _J=lambda p:json.load(open(f'{_H}/{p}',encoding='utf8'))
def 언덕(): n=set(_J('언덕남김.json')); return {k:v for k,v in _J('../40-1/자리.json').items() if int(k) in n}
def 꾸민(): return _J('../49-0/자리.json')
def 있는(): return {**언덕(),**꾸민()}
