"""지금 정본(saves) 그대로 위에서 본 전체 지도. 12-2/fullmap.py 의 그리기만 빌림. python 전체지도새로.py <날짜>"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); F=H+'/../12-2'; sys.path[:0]=[F,H+'/../../Source']; TAG=sys.argv[1]
if __name__=='__main__':
    W=os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치'); s=open(F+'/fullmap.py',encoding='utf8').read().split("if __name__ == '__main__':")[0].split('\n')
    s=[f'W_={W!r}' if q.startswith('W_ =') else q.replace("TAG = '20261128'",f'TAG={TAG!r}') for q in s]; g={'__file__':F+'/fullmap.py','__name__':'fm'}; exec('\n'.join(s),g); assert g['TAG']==TAG and g['REGION'].as_posix().lower().startswith(W.replace('\\','/').lower()),g['REGION']
    d,o=g['render'](); I=g['Image'].fromarray(o); I.resize((3000,3000),g['Image'].BOX).save(g['DST']/f'전체지도_{TAG}.png',optimize=True); print('끝',g['REGION'])
