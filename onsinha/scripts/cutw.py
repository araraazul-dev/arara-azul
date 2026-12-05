import numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as ndi
def cutw(p,th=249,open_it=1):
    im=Image.open(p).convert('RGB'); a=np.asarray(im).astype(int)
    near=a.min(2)>=th
    lab,n=ndi.label(near)
    edge=set(lab[0,:])|set(lab[-1,:])|set(lab[:,0])|set(lab[:,-1]);edge.discard(0)
    bg=np.isin(lab,list(edge)); fg=~bg
    if open_it: fg=ndi.binary_opening(fg,iterations=open_it)
    l2,n2=ndi.label(fg);sz=ndi.sum(fg,l2,range(1,n2+1));fg=l2==(1+int(np.argmax(sz)))
    fg=ndi.binary_fill_holes(ndi.binary_closing(fg,iterations=2))
    m=Image.fromarray((fg*255).astype('uint8')).filter(ImageFilter.GaussianBlur(0.8))
    r=im.copy();r.putalpha(m);return r.crop(r.getbbox())
