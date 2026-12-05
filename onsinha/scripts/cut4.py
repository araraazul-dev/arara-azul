import numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as ndi
def cut4(path,th=253,H=720,W=700,bgp='/downloads/state/onca_bg.png',out=None,center=(500,500),holes=True,glob=False):
    im=Image.open(path).convert('RGB');a=np.array(im).astype(int)
    white=(a.min(2)>=th)
    # fundo = branco conectado às bordas
    if glob:
        prod0=~white
        white=white
    lab,n=ndi.label(white);edge=set(lab[0,:])|set(lab[-1,:])|set(lab[:,0])|set(lab[:,-1]);edge.discard(0)
    bg=white if glob else np.isin(lab,list(edge))
    prod=~bg
    prod=ndi.binary_opening(prod,iterations=2)          # tira fiapos
    lab2,n2=ndi.label(prod);sz=ndi.sum(prod,lab2,range(1,n2+1))
    prod=np.isin(lab2,[i+1 for i,s in enumerate(sz) if s>0.15*sz.max()])
    if holes:prod=ndi.binary_fill_holes(prod)
    prod=ndi.binary_erosion(prod,iterations=1)
    al=Image.fromarray((prod*255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.0))
    r=im.copy();r.putalpha(al);r=r.crop(r.getbbox())
    s=min(H/r.height,W/r.width,1.6)
    r=r.resize((round(r.width*s),round(r.height*s)),Image.LANCZOS)
    bgi=Image.open(bgp).convert('RGB').resize((1000,1000))
    bgi.paste(r,(center[0]-r.width//2,center[1]-r.height//2),r)
    if out:
        bgi.save(out,quality=95)
        import hashlib;open('/downloads/state/onca_ok.txt','a').write(hashlib.sha1(open(out,'rb').read()).hexdigest()+'\n')
    return r.size

def cut5(path,tol=8,minhole=400,H=720,W=720,out=None,center=(500,500)):
    """fundo = cor da borda (por linha) conectado à borda + vãos internos de fundo com área>=minhole (alça, mangueira)"""
    import hashlib
    im=Image.open(path).convert('RGB');a=np.array(im).astype(int);h,w,_=a.shape
    bgc=np.zeros_like(a)
    for y in range(h):bgc[y]=np.median(np.concatenate([a[y,:8],a[y,-8:]]),0)
    close=np.abs(a-bgc).max(2)<=tol
    lab,n=ndi.label(close);ed=set(lab[0,:])|set(lab[-1,:])|set(lab[:,0])|set(lab[:,-1]);ed.discard(0)
    bg=np.isin(lab,list(ed))
    for i in range(1,n+1):
        if i in ed:continue
        m=lab==i
        if m.sum()>=minhole:bg|=m
    prod=~bg
    prod=ndi.binary_opening(prod,iterations=1)
    l2,n2=ndi.label(prod);sz=ndi.sum(prod,l2,range(1,n2+1));prod=l2==(1+int(np.argmax(sz)))
    al=Image.fromarray((ndi.binary_erosion(prod)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(1))
    r=im.copy();r.putalpha(al);r=r.crop(r.getbbox())
    s=min(H/r.height,W/r.width,2.4);r=r.resize((round(r.width*s),round(r.height*s)),Image.LANCZOS)
    bgi=Image.open('/downloads/state/onca_bg.png').convert('RGB').resize((1000,1000))
    bgi.paste(r,(center[0]-r.width//2,center[1]-r.height//2),r)
    if out:
        bgi.save(out,quality=95);open('/downloads/state/onca_ok.txt','a').write(hashlib.sha1(open(out,'rb').read()).hexdigest()+'\n')
    return r.size
