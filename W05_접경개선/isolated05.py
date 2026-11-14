"""Launch this project's QA client on a temporary, non-displayed Windows desktop."""
from pathlib import Path
import ctypes as c,sys,subprocess,uuid,os
from ctypes import wintypes as w
class Startup(c.Structure):
    _fields_=[('cb',w.DWORD),('reserved',w.LPWSTR),('desktop',w.LPWSTR),('title',w.LPWSTR),
              *[(k,w.DWORD) for k in ('x','y','xs','ys','xc','yc','fill','flags')],('show',w.WORD),('size',w.WORD),('p',c.c_void_p),('si',w.HANDLE),('so',w.HANDLE),('se',w.HANDLE)]
class Proc(c.Structure):
    _fields_=[('process',w.HANDLE),('thread',w.HANDLE),('pid',w.DWORD),('tid',w.DWORD)]
def main():
    d=Path(__file__).resolve().parent
    if len(sys.argv)!=4 or sys.argv[1] not in ['before','after'] or not all(v.isdigit() and 0<=int(v)<=18 for v in sys.argv[2].split(',')) or not sys.argv[3].isalnum():raise ValueError('before/after runs label')
    api=c.WinDLL('user32',use_last_error=True);k=c.WinDLL('kernel32',use_last_error=True)
    api.CreateDesktopW.restype=w.HANDLE;api.CreateDesktopW.argtypes=[w.LPCWSTR,w.LPCWSTR,c.c_void_p,w.DWORD,w.DWORD,c.c_void_p];api.CloseDesktop.argtypes=[w.HANDLE]
    k.CreateProcessW.argtypes=[w.LPCWSTR,w.LPWSTR,c.c_void_p,c.c_void_p,w.BOOL,w.DWORD,c.c_void_p,w.LPCWSTR,c.POINTER(Startup),c.POINTER(Proc)]
    k.WaitForSingleObject.argtypes=[w.HANDLE,w.DWORD];k.GetExitCodeProcess.argtypes=[w.HANDLE,c.POINTER(w.DWORD)];k.CloseHandle.argtypes=[w.HANDLE]
    label='BearLocalQA'+uuid.uuid4().hex;desk=api.CreateDesktopW(label,None,None,0,0x01ff,None)
    if not desk:raise c.WinError(c.get_last_error())
    si=Startup();si.cb=c.sizeof(si);si.desktop=label;pi=Proc()
    args=[sys.executable,'-X','utf8',str(d/'client.py'),*sys.argv[1:]]
    try:
        if not k.CreateProcessW(sys.executable,c.create_unicode_buffer(subprocess.list2cmdline(args)),None,None,False,0x08000000,None,str(d),c.byref(si),c.byref(pi)):raise c.WinError(c.get_last_error())
        k.CloseHandle(pi.thread);k.WaitForSingleObject(pi.process,0xffffffff);code=w.DWORD();k.GetExitCodeProcess(pi.process,c.byref(code));k.CloseHandle(pi.process);return code.value
    finally:api.CloseDesktop(desk)
if __name__=='__main__':sys.exit(main())
