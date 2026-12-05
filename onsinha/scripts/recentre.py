import numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as ndi
def recentre(base,out,cols=None,bg='/downloads/state/onca_bg.png'):
    im=Image.open(base).convert('RGB');W,H=im.size
    bgi=Image.open(bg).convert('RGB').resize((W,H))
    a=np.array(im).astype(int);b=np.array(bgi).astype(int)
    m=np.abs(a-b).max(2)>14
    if cols: m[:,:cols[0]]=False;m[:,cols[1]:]=False
    m=ndi.binary_opening(m,iterations=1);m=ndi.binary_closing(m,iterations=3);m=ndi.binary_fill_holes(m)
    lab,n=ndi.label(m)
    if n>1:
        sz=ndi.sum(m,lab,range(1,n+1));m=np.isin(lab,[i+1 for i,s in enumerate(sz) if s>0.15*sz.max()])
    ys,xs=np.where(m);x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max()
    al=Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.GaussianBlur(0.7))
    p=im.copy();p.putalpha(al);p=p.crop((x0,y0,x1+1,y1+1))
    r=bgi.copy();r.paste(p,((W-p.width)//2,(H-p.height)//2),p);r.save(out,quality=95)
    return (x0,y0,x1,y1)
