import sys
from PIL import Image,ImageFilter
import numpy as np,hashlib
from scipy import ndimage as ndi
def mlcut(src,out,thr=80,H=780,dil=1,hole=6000):
    im=Image.open(src).convert('RGB');a=np.array(im).astype(int)
    dark=ndi.binary_opening(a.max(2)<thr,iterations=3)
    lab,n=ndi.label(dark);sz=ndi.sum(dark,lab,range(1,n+1));m=lab==(1+int(np.argmax(sz)))
    inv=~m;l2,n2=ndi.label(inv);s2=ndi.sum(inv,l2,range(1,n2+1))
    for i,s in enumerate(s2):
        if s<hole:m|=(l2==i+1)
    if dil:m=ndi.binary_dilation(m,iterations=dil)
    al=Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.0))
    r=im.copy();r.putalpha(al);r=r.crop(r.getbbox())
    s=H/r.height;r=r.resize((round(r.width*s),H),Image.LANCZOS)
    bg=Image.open('/downloads/state/onca_bg.png').convert('RGB').resize((1000,1000))
    bg.paste(r,(500-r.width//2,500-r.height//2),r);bg.save(out,quality=95)
    open('/downloads/state/onca_ok.txt','a').write(hashlib.sha1(open(out,'rb').read()).hexdigest()+'\n')
if __name__=='__main__':mlcut(sys.argv[1],sys.argv[2])
