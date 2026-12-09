"""설치 기록(command_storage.dat) 읽어 상자 목록 만들기(읽기만). → 설치상자_지금.json"""
import sys, os, gzip, json
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b31_io as io, b94_lib as L
H = os.path.dirname(os.path.abspath(__file__))
_, root = io.parse(gzip.decompress((L.AW / 'data/bt_place/command_storage.dat').read_bytes()))
log = root['data'][1]['contents'][1]['s'][1]['log'][1][1]
print('기록', len(log)); e0 = log[0]; print({k: e0[k] for k in e0})
out = []
for i, e in enumerate(log):
    bx = e['box'][1]; b = [io.gint(bx, k) for k in ('x1', 'z1', 'x2', 'z2', 'y1', 'y2')]
    out.append(dict(i=i, label=e['label'][1], n=e['n'][1], box=b))
json.dump(out, open(os.path.join(H, '설치상자_지금.json'), 'w', encoding='utf8'), ensure_ascii=False)
old = json.load(open(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\나무시안\설치상자.json', encoding='utf-8'))
ob = {tuple(o['box']) for o in old}
new = [o for o in out if tuple(o['box']) not in ob]
print('옛 목록', len(old), '지금', len(out), '옛 목록에 없는 상자', len(new), new[:10])
