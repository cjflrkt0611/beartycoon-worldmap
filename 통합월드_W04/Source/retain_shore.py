from shared import *
from terrain import G,O,STORE
def retain(M):
    # The user's latest image is W03. Hold its mainland coast fixed while moving the islands.
    p=ROOT/'통합월드_W03';g=mmap(p/'QA/actual/ground.npy')
    lab,n=nd.label(g>=62);counts=np.bincount(lab.ravel());counts[0]=0;main=lab==counts.argmax()
    z0,z1,x0,x1=3580,4870,2380,5160;s=np.s_[z0:z1,x0:x1]
    land=main[s];dist=nd.distance_transform_edt(~land);inland=nd.distance_transform_edt(land)
    influence=ease((58-dist)/18)*ease((180-inland)/65)
    previous=g[s];current=np.where(M['mode'][s],M['elevation'][s],G[s])
    target=np.rint(current+(previous-current)*influence).astype('i2')
    use=(influence>0)&(target!=current)&(M['mode'][s]!=2)&(O[s]==0)&~((lab[s]!=counts.argmax())&(previous>=62))
    M['mode'][s][use]=1;M['elevation'][s][use]=target[use]
    skin=mmap(p/'Editing/skin.npy')[s]
    skin=np.where(target<62,np.where(skin>0,skin,getid('gravel')),np.where(skin>0,skin,getid('grass_block')))
    M['skin'][s][use]=skin[use];M['bio'][s][use]=np.where(target<62,9,0)[use]

