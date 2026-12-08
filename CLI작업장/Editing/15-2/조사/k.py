import numpy as np,sys,glob
for f in ["Editing/15-1/모자이크_후.npz"]+glob.glob("Editing/15-0/*.npz")+glob.glob("Editing/14-*/*.npz")+glob.glob("Editing/15-0/길/*.npz"):
    try:
        d=np.load(f,allow_pickle=True)
        print(f,[(k,d[k].shape,d[k].dtype) for k in d.files][:20])
    except Exception as e: print(f,e)
