"""Recover the delivered save on a new path from a matching W05. Python's standard library only."""
from pathlib import Path
import json,hashlib,zipfile,shutil,sys,struct,tempfile
D=Path(__file__).resolve().parent
SOURCE=D/'baseline/BearTycoon_W05_Harbor'
FINAL=D/'BearTycoon_W05_Borders'
PATCH=D/'Editing/접경_청크패치.zip'
def sha(blob):return hashlib.sha256(blob).hexdigest()
def sector(data,i):
    loc=int.from_bytes(data[i*4:i*4+4],'big');pos=(loc>>8)*4096
    return data[pos:pos+(loc&255)*4096] if loc else b''
def create():
    manifest={}
    with zipfile.ZipFile(PATCH,'w',zipfile.ZIP_DEFLATED,compresslevel=4) as arc:
        for target in sorted(FINAL.rglob('*')):
            if not target.is_file():continue
            path=target.relative_to(FINAL).as_posix();original=(SOURCE/path).read_bytes();after=target.read_bytes()
            m=manifest[path]={'source':sha(original),'final':sha(after)}
            if original==after:continue
            if target.suffix!='.mca':arc.writestr(path,after);m['whole']=True;continue
            header=after[:8192];arc.writestr(path+'/header',header);diff=[];m['sectors']=diff;m['length']=len(after)
            for i in range(1024):
                rec=sector(after,i)
                if rec!=sector(original,i):
                    diff.append(i);arc.writestr(path+'/'+str(i),rec)
        arc.writestr('manifest.json',json.dumps(manifest,sort_keys=True))
def recover(target=None):
    if target is not None:
        if target.exists():raise FileExistsError('Choose a new destination: '+str(target))
        target.mkdir(parents=True)
    checked=0
    predecessor=D.parent/'W05_부분개선/BearTycoon_W05_Harbor.zip'
    with zipfile.ZipFile(PATCH) as arc:
        for path,m in json.loads(arc.read('manifest.json')).items():
            if (SOURCE/path).is_file():src=(SOURCE/path).read_bytes()
            else:
                with zipfile.ZipFile(predecessor) as baseline:src=baseline.read('BearTycoon_W05_Harbor/'+path)
            if sha(src)!=m['source']:raise ValueError('Original W05 checksum mismatch: '+path)
            if m.get('whole'):out=arc.read(path)
            elif 'sectors' in m:
                out=bytearray(m['length']);out[:8192]=arc.read(path+'/header');diff=set(m['sectors'])
                for i in range(1024):
                    loc=int.from_bytes(out[i*4:i*4+4],'big')
                    if loc:
                        off=(loc>>8)*4096;rec=arc.read(path+'/'+str(i)) if i in diff else sector(src,i);out[off:off+len(rec)]=rec
            else:out=src
            if sha(out)!=m['final']:raise ValueError('Reconstruction checksum mismatch: '+path)
            if target is not None:
                p=target/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(out)
            checked+=1
    return checked
if __name__=='__main__':
    if sys.argv[1:] == ['--create']:create();print('Verified',recover(),'files')
    elif sys.argv[1:] == ['--check']:print('Verified',recover(),'files')
    elif len(sys.argv)==2:print('Recovered',recover(Path(sys.argv[1]).resolve()),'files')
    else:raise SystemExit('replay05.py --check | NEW_FOLDER')

