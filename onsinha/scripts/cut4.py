import sys;sys.path.insert(0,'/downloads/state')
import numpy as np,cut2
from PIL import Image,ImageFilter
from scipy import ndimage as ndi
def cut4(src,T=244,hole_diff=55,minarea=50,roi=None,shadow=0.0,drop=None,hull=False,keep_min=0.04,erase=None,pale=None,add=None,clip=None):
    im=Image.open(src).convert('RGB');a=np.asarray(im).astype(int)
    mn=a.min(2);lum=a.mean(2)
    white=mn>=T
    lab,_=ndi.label(white)
    edge=set(lab[0])|set(lab[-1])|set(lab[:,0])|set(lab[:,-1]);edge.discard(0)
    bg=np.isin(lab,list(edge))
    fg=~bg
    fg=ndi.binary_opening(fg,iterations=1)
    l,n=ndi.label(fg);sz=ndi.sum(fg,l,range(1,n+1))
    fg=np.isin(l,[i+1 for i,s in enumerate(sz) if s>=keep_min*max(sz)])
    if drop:
        for (x0,y0,x1,y1) in drop:
            sub=fg.copy();sub[:]=False;sub[y0:y1,x0:x1]=True
            l,n=ndi.label(fg)
            ids=set(np.unique(l[sub]));ids.discard(0)
            # remove only components fully inside box
            for i in ids:
                ys,xs=np.where(l==i)
                if xs.min()>=x0 and xs.max()<x1 and ys.min()>=y0 and ys.max()<y1: fg[l==i]=False
    if erase:
        for (x0,y0,x1,y1) in erase: fg[y0:y1,x0:x1]=False
    if pale:
        for (x0,y0,x1,y1,t) in pale:
            sub=np.zeros_like(fg);sub[y0:y1,x0:x1]=True
            fg&=~(sub&(mn>=t)&((a.max(2)-mn)<=25))
        fg=ndi.binary_opening(fg,iterations=1)
    if hull:
        from scipy.spatial import ConvexHull
        l,n=ndi.label(fg)
        from PIL import ImageDraw
        out=np.zeros_like(fg)
        for i in range(1,n+1):
            ys,xs=np.where(l==i)
            if len(ys)<50: continue
            pts=np.c_[xs,ys];h=ConvexHull(pts)
            pm=Image.new('L',im.size,0);ImageDraw.Draw(pm).polygon([tuple(p) for p in pts[h.vertices]],fill=255)
            out|=np.asarray(pm)>0
        fg=out
    else:
        fg=ndi.binary_fill_holes(fg)
    # holes: pure-white enclosed regions whose ring is much darker
    cand=(mn>=250)&fg
    lc,nc=ndi.label(cand)
    H,W=mn.shape
    for i in range(1,nc+1):
        r=lc==i
        if r.sum()<minarea: continue
        if roi is not None:
            ys,xs=np.where(r);cx,cy=xs.mean(),ys.mean()
            if not any(x0<=cx<x1 and y0<=cy<y1 for (x0,y0,x1,y1) in roi): continue
        d=ndi.binary_dilation(r,iterations=4)&~r&fg
        if d.sum()==0: continue
        if lum[r].mean()-lum[d].mean()>=hole_diff:
            fg&=~ndi.binary_dilation(r,iterations=1)
    if shadow>0:
        ys,xs=np.where(fg);y0,y1=ys.min(),ys.max()
        mx=a.max(2)
        sh=fg&((mx-mn)<=12)&(mn>=150)&(mn<=244);sh[:int(y1-shadow*(y1-y0)),:]=False
        l3,n3=ndi.label(sh);touch=ndi.binary_dilation(~fg,iterations=3)&sh
        ids=set(np.unique(l3[touch]));ids.discard(0)
        fg&=~ndi.binary_dilation(np.isin(l3,list(ids)),iterations=1)
        fg=ndi.binary_opening(fg,iterations=1)
    from PIL import ImageDraw as _D
    def _pm(poly):
        pm=Image.new('L',im.size,0);_D.Draw(pm).polygon(poly,fill=255);return np.asarray(pm)>0
    if add:
        for p in add: fg|=_pm(p)
    if clip:
        for p in clip: fg&=_pm(p)
    m=Image.fromarray((fg*255).astype('uint8')).filter(ImageFilter.GaussianBlur(0.7))
    r=im.copy();r.putalpha(m);return r.crop(r.getbbox())
if __name__=='__main__':
    import json
    k,src,out=sys.argv[1:4];kw=json.loads(sys.argv[4]) if len(sys.argv)>4 else {}
    cut2.comp(cut4(src,**kw),out)
