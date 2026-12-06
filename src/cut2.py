import numpy as np,os
from PIL import Image,ImageFilter
from scipy import ndimage as ndi
def cut(path,th=246,holes=True,shadow=True,vidro=None,vidro_alpha=0.55,vidro_tom=(165,195,210)):
    im=Image.open(path).convert('RGB');a=np.asarray(im).astype(int)
    white=(a.min(2)>=th)
    lab,n=ndi.label(white)
    edge=set(lab[0,:])|set(lab[-1,:])|set(lab[:,0])|set(lab[:,-1]);edge.discard(0)
    fg=~np.isin(lab,list(edge))
    lab2,n2=ndi.label(fg);sizes=ndi.sum(fg,lab2,range(1,n2+1))
    keep=[i+1 for i,s in enumerate(sizes) if s>0.002*fg.size]
    fg=np.isin(lab2,keep);fg=ndi.binary_fill_holes(fg)
    # remove interior background holes (handles, gaps): interior pure-white comps
    inner=white&~np.isin(lab,list(edge))
    li,ni=ndi.label(inner)
    if ni and holes:
        sz=ndi.sum(inner,li,range(1,ni+1))
        big=[i+1 for i,v in enumerate(sz) if v>=0.0004*inner.size]
        hole=np.isin(li,big)
        hole=ndi.binary_dilation(hole,iterations=1)&white|hole
        fg=fg&~hole
    if shadow:
        # remove contact shadow: light neutral-gray pixels in the bottom 22% of the object, connected to the outside
        ys,xs=np.where(fg)
        if len(ys):
            y0,y1=ys.min(),ys.max();lim=y1-0.30*(y1-y0)
            mx=a.max(2);mn=a.min(2)
            sh=fg&((mn>=110)&(mn<=244)&((mx-mn)<=14))
            sh[:int(lim),:]=False
            if vidro:
                from PIL import ImageDraw
                _pm=Image.new('L',im.size,0);ImageDraw.Draw(_pm).polygon(vidro,fill=255)
                sh&=~(np.asarray(_pm)>0)
            l3,n3=ndi.label(sh)
            out=~fg
            touch=ndi.binary_dilation(out,iterations=2)
            ids=set(np.unique(l3[touch&sh]));ids.discard(0)
            rm=np.isin(l3,list(ids))
            fg=fg&~rm
            fg=ndi.binary_opening(fg,iterations=1)|(fg&~ndi.binary_dilation(rm,iterations=0))
    m=Image.fromarray((fg*255).astype('uint8')).filter(ImageFilter.GaussianBlur(0.8))
    r=im.copy()
    if vidro:  # vidro=[(x,y),...] poligono em px da imagem original: pixels claros/neutros ficam semitransparentes (onca visivel)
        from PIL import ImageDraw
        pm=Image.new('L',im.size,0);ImageDraw.Draw(pm).polygon(vidro,fill=255)
        pa=np.asarray(pm)>0
        light=(a.min(2)>=200)&((a.max(2)-a.min(2))<=18)
        al=np.asarray(m).astype(float)
        sel=pa&light&(al>0)
        al[sel]=al[sel]*vidro_alpha
        arr=np.asarray(r).copy().astype(float)
        # tom de vidro (azul-acinzentado) + reflexo diagonal mais claro/opaco
        yy,xx=np.mgrid[0:arr.shape[0],0:arr.shape[1]]
        ys2,xs2=np.where(sel);cx=(xs2.min()+xs2.max())/2 if len(xs2) else 0
        refl=sel&(((xx-yy*0.9)%140)<22)
        arr[sel]=0.35*arr[sel]+0.65*np.array(vidro_tom)
        arr[refl]=0.4*arr[refl]+0.6*np.array([245,250,252])
        al[refl]=np.minimum(255,al[refl]*1.5)
        r=Image.fromarray(arr.clip(0,255).astype('uint8'))
        # vidro: tom levemente azulado/escuro para nao ficar apagado
        m=Image.fromarray(al.astype('uint8'))
    r.putalpha(m);return r.crop(r.getbbox())
def comp(prod,out,H=1040,W=1040,N=1600):
    """canvas 1600x1600; produto ~65% (1040px). Avisa se a fonte precisa ampliar >1.15x (baixa resolucao)."""
    b=Image.open('/downloads/state/onca_bg.png').convert('RGB').resize((N,N),Image.LANCZOS)
    s=min(H/prod.height,W/prod.width)
    if s>1.15: print('AVISO baixa resolucao: ampliacao %.2fx (procure foto maior)'%s)
    p=prod.resize((round(prod.width*s),round(prod.height*s)),Image.LANCZOS)
    b.paste(p,((N-p.width)//2,(N-p.height)//2),p)
    for q in (96,93,90,85):
        b.save(out,'JPEG',quality=q,optimize=True,subsampling=0)
        if os.path.getsize(out)<2500000:break
