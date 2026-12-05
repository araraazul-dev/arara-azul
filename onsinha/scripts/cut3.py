import numpy as np,os
from PIL import Image,ImageFilter
from scipy import ndimage as ndi
def cut(path,th=246,hole_th=252,hole_min=250):
    im=Image.open(path).convert('RGB');a=np.asarray(im).astype(int)
    white=(a.min(2)>=th)
    lab,n=ndi.label(white)
    edge=set(lab[0,:])|set(lab[-1,:])|set(lab[:,0])|set(lab[:,-1]);edge.discard(0)
    bg=np.isin(lab,list(edge))
    # buracos internos: regiões quase brancas puras, grandes, fechadas
    hw=(a.min(2)>=hole_th)
    hl,hn=ndi.label(hw)
    sizes=ndi.sum(hw,hl,range(1,hn+1))
    for i,s in enumerate(sizes):
        if s>=hole_min:
            bg|=ndi.binary_dilation(hl==(i+1),iterations=1)
    fg=~bg
    lab2,n2=ndi.label(fg);sz=ndi.sum(fg,lab2,range(1,n2+1))
    keep=[i+1 for i,s in enumerate(sz) if s>0.002*fg.size]
    fg=np.isin(lab2,keep)
    m=Image.fromarray((fg*255).astype('uint8')).filter(ImageFilter.GaussianBlur(0.8))
    r=im.copy();r.putalpha(m);return r.crop(r.getbbox())
