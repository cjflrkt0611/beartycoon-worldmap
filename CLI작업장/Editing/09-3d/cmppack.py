"""새 설치팩(Editing/08-0_설치팩/bt_place) vs 정본 세계 datapacks/bt_place: 내용 다른 파일 목록(읽기만)"""
import os, hashlib, json
A = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\08-0_설치팩\bt_place'
B = os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\datapacks\bt_place')
def walk(r):
    o = {}
    for d, _, fs in os.walk(r):
        for f in fs:
            p = os.path.join(d, f); o[os.path.relpath(p, r)] = p
    return o
a, b = walk(A), walk(B)
def h(p): return hashlib.sha1(open(p, 'rb').read()).hexdigest()
diff = sorted(k for k in set(a) & set(b) if not k.endswith('.nbt') and h(a[k]) != h(b[k]))
nbtdiff = sum(1 for k in set(a) & set(b) if k.endswith('.nbt') and h(a[k]) != h(b[k]))
out = dict(새=len(a), 정본=len(b), 새에만=sorted(set(a) - set(b)), 정본에만=sorted(set(b) - set(a)), 다른함수_등=diff, nbt해시다름_gzip시각포함=nbtdiff)
json.dump(out, open(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\09-3d\설치팩_정본비교.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(len(a), len(b), '새에만', len(out['새에만']), '정본에만', len(out['정본에만']), '다름', len(diff), diff[:20], 'nbt', nbtdiff)
