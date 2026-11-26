r"""11-4 전: 지금 설치팩 생성본(11-2, BT_VER 2)을 백업. python -I -X utf8 -B backup_pack.py"""
import shutil, os
WS = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'
src = os.path.join(WS, 'Editing', '08-0_설치팩', 'bt_place')
dst = os.path.join(WS, '백업', '11-4', 'bt_place_v2')
if os.path.exists(dst):
    print('이미 있음', dst)
else:
    shutil.copytree(src, dst, copy_function=shutil.copy2)
    n = sum(len(f) for _, _, f in os.walk(dst))
    print('백업', dst, '파일', n)
