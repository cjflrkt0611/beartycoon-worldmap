from shared import *
from zipfile import ZipFile,ZIP_DEFLATED
def package():
    dest=OUT3/'BearTycoon_W04_Play_6000.zip';tmp=dest.with_suffix('.tmp')
    with ZipFile(tmp,'w',ZIP_DEFLATED,compresslevel=4) as zipf:
        for src in sorted(W04.rglob('*')):
            if src.is_file():zipf.write(src,src.relative_to(W04.parent))
    tmp.replace(dest)
    with ZipFile(dest) as zipf:
        assert zipf.testzip() is None
        files=zipf.namelist()
        for name in files:
            assert digest(zipf.read(name))==digest((W04.parent/name).read_bytes())
        assert sum(n.endswith('.mca') for n in files)==144 and f'{W04.name}/level.dat' in files
    qsave('package.json',{'file':dest.name,'bytes':dest.stat().st_size,'sha256':digest(dest.read_bytes()),'crc_checked':True,'files_verified_byte_for_byte':len(files)})
if __name__=='__main__':package()
