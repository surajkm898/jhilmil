import cv2,numpy as np,glob,sys
F=sorted(f for f in glob.glob('../../log3d/*.webp') if '_n' not in f); O=[]
for f in F:
    a=cv2.imread(f,-1); R=a[600:1030,60:420,:3].astype(np.float32); px,py=(134,134) if f[-8:-5] in('m17','w01') else (210,355); X,Y=np.meshgrid(np.arange(360)-px,np.arange(430)-py); d=np.hypot(X,Y); r=18
    m=np.clip((r+2-d)/4,0,1)[...,None]; L=(R@np.array([.114,.587,.299],np.float32))[...,None]/255; B=np.array([.10,.24,.46],np.float32); T=np.clip(L*1.15,0,1)*B/ (B@np.array([.114,.587,.299],np.float32))*.42; new=R*(1-m)+np.clip(T,0,1)*255*m
    print(f[-9:],(px+60,py+600),r); O.append(np.hstack([R[max(0,py-60):py+60,max(0,px-60):px+60],new[max(0,py-60):py+60,max(0,px-60):px+60]]).copy())
    if len(sys.argv)>1:
        a[600:1030,60:420,:3]=np.clip(new,0,255).astype(np.uint8); from PIL import Image; Image.fromarray(a[...,[2,1,0,3]]).save(f,quality=88,method=6,exact=True)
O=[cv2.resize(o.astype(np.uint8),(240,120)) for o in O]; 
while len(O)%5: O.append(O[0]*0)
cv2.imwrite('/tmp/eye.jpg',np.vstack([np.hstack(O[i:i+5]) for i in range(0,len(O),5)]))
