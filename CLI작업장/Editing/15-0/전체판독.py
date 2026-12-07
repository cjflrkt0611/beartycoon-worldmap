"""15-0 4번 삼각형 배치 조사용: 정본 전체(0–6000) 열 판독(읽기만). 결과 Editing/12-2/판독_전체_20261207.npz"""
import sys, os
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L
os.environ['C12_REGION'] = str(L.AR)
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\12-2')
if __name__ == '__main__':
    import c12, time
    t = time.time(); d = c12.read_box(sys.argv[1] if len(sys.argv) > 1 else '전체_20261207', 0, 0, 6000, 6000, procs=10); print('끝', round(time.time() - t), 's', d['ground'].shape, c12.REGION)
