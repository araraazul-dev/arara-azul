import numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as ndi
def rgba(path,th=250,crop=None):
    im=Image.open(path).convert('RGB')
    if crop: im=im.crop(crop)
    a=np.array(im).astype(int);white=a.min(2)>=th
    lab,n=ndi.label(white);ed=set(lab[0,:])|set(lab[-1,:])|set(lab[:,0])|set(lab[:,-1]);ed.discard(0)
    prod=~np.isin(lab,list(ed));prod=ndi.binary_opening(prod,iterations=2)
    l2,n2=ndi.label(prod);sz=ndi.sum(prod,l2,range(1,n2+1));prod=l2==(1+int(np.argmax(sz)))
    prod=ndi.binary_fill_holes(prod);prod=ndi.binary_erosion(prod,iterations=2)
    al=Image.fromarray((prod*255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.2))
    r=im.copy();r.putalpha(al);return r.crop(r.getbbox())
def put(items,out,H=620,W=900,gap=-40):
    import hashlib
    bg=Image.open('/downloads/state/onca_bg.png').convert('RGB').resize((1000,1000))
    rs=[]
    for r in items:
        s=H/r.height;rs.append(r.resize((round(r.width*s),round(r.height*s)),Image.LANCZOS))
    tw=sum(r.width for r in rs)+gap*(len(rs)-1)
    if tw>W:
        k=W/tw;rs=[r.resize((round(r.width*k),round(r.height*k)),Image.LANCZOS) for r in rs];tw=sum(r.width for r in rs)+round(gap*k)*(len(rs)-1)
    x=500-tw//2
    for r in rs:
        bg.paste(r,(x,500-r.height//2),r);x+=r.width+gap
    bg.save(out,quality=95);open('/downloads/state/onca_ok.txt','a').write(hashlib.sha1(open(out,'rb').read()).hexdigest()+'\n')
