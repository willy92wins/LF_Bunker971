import numpy as np
from PIL import Image,ImageFilter
Image.MAX_IMAGE_PIXELS=None
old=np.asarray(Image.open('ao_r3.png'))[...,1].astype(np.float32)
new=old.copy();tot=0;A={}
for fl in('l01','l02','l03','l04'):
    a=[];
    for r in('r3','r4'):
        q=np.asarray(Image.open(f'ao_{r}_{fl}.png').convert('RGBA'));a.append((q[...,0].astype(np.float32),np.asarray(Image.open(f'mk_{r}_{fl}.png'))>0))
    A[fl]=a;ok=a[0][1]&a[1][1];tot=tot+ok.astype(np.uint8)
print('solapes entre plantas',int((tot>1).sum()),'cubierto',float((tot>0).mean()))
for fl,((b3,o3),(b4,o4)) in A.items():
    ok=o3&o4;print(fl,'texeles',int(ok.sum()),'corr vieja/mi R3',round(float(np.corrcoef(old[ok],b3[ok])[0,1]),3))
    xs=[];ys=[]
    for k in range(0,256,8):
        s=ok&(b3>=k)&(b3<k+8)
        if s.sum()>400:xs.append(k+3.5);ys.append(float(np.median(old[s])))
    ys=np.maximum.accumulate(ys);print([(int(x),int(y)) for x,y in zip(xs,ys)])
    d=np.asarray(Image.fromarray(np.where(ok,np.clip(b4-b3+128,0,255),128).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(np.float32)-128
    m=np.clip((np.abs(d)-2)/4,0,1);m=np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)/255*ok
    b4s=np.asarray(Image.fromarray(b4.astype(np.uint8)).filter(ImageFilter.MedianFilter(3))).astype(np.float32)
    v=np.interp(b4s,xs,ys);new=new*(1-m)+v*m;print('cambiado',int((m>.5).sum()))
o=np.zeros(old.shape+(3,),np.uint8)+255;o[...,1]=np.clip(new,0,255)
Image.fromarray(o).save('contact971_as.png')
Image.fromarray(np.hstack([old[400:760],new[400:760]]).astype(np.uint8)[:, :]).resize((2048,90)).save('cmp.png')
W=np.vstack([old[0:1000,0:2400],new[0:1000,0:2400]]).astype(np.uint8);Image.fromarray(W).resize((1600,1333)).save('cmp.jpg')
