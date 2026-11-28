"""잘못 12-7 폴더에 쓰인 12-10 파일을 12-10 의 _잘못쓴것/ 으로 옮김(지우지 않음)."""
import os, shutil
H = os.path.dirname(os.path.abspath(__file__))
P7 = os.path.join(os.path.dirname(H), '12-7')
D = os.path.join(H, '_잘못쓴것')
os.makedirs(D, exist_ok=True)
for rel in (os.path.join('schem', 'bt_vol_v11_stack.schem'), 'vol_v11_stack.pkl', '만들기.json', '검사10.json'):
    p = os.path.join(P7, rel)
    if os.path.exists(p):
        shutil.move(p, os.path.join(D, os.path.basename(rel)))
        print('옮김', rel)
print(sorted(os.listdir(os.path.join(P7, 'schem'))))
