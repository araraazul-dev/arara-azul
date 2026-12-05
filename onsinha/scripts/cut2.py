import numpy as np,os
from PIL import Image,ImageFilter
from scipy import ndimage as ndi
def cut(path,th=246):
    im=Image.open(path).convert('RGB');a=np.asarray(im).astype(int)
    white=(a.min(2)>=th)
    lab,n=ndi.label(white)
    edge=set(lab[0,:])|set(lab[-1,:])|set(lab[:,0])|set(lab[:,-1]);edge.discard(0)
    fg=~np.isin(lab,list(edge))
    lab2,n2=ndi.label(fg);sizes=ndi.sum(fg,lab2,range(1,n2+1))
    keep=[i+1 for i,s in enumerate(sizes) if s>0.002*fg.size]
    fg=np.isin(lab2,keep);fg=ndi.binary_fill_holes(fg)
    m=Image.fromarray((fg*255).astype('uint8')).filter(ImageFilter.GaussianBlur(0.8))
    r=im.copy();r.putalpha(m);return r.crop(r.getbbox())
def comp(prod,out,H=880,W=800):
    b=Image.open('/downloads/state/onca_bg.png').convert('RGB').copy()
    s=min(H/prod.height,W/prod.width);p=prod.resize((round(prod.width*s),round(prod.height*s)),Image.LANCZOS)
    b.paste(p,((1000-p.width)//2,(1000-p.height)//2),p)
    for q in (95,92,88,82):
        b.save(out,'JPEG',quality=q,optimize=True,subsampling=0)
        if os.path.getsize(out)<480000:break
