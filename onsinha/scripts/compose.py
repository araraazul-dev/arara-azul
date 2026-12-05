import sys,numpy as np,os
from PIL import Image,ImageFilter
from scipy import ndimage as ndi
def cut(path,th=235):
    im=Image.open(path).convert('RGB');a=np.asarray(im).astype(int)
    white=(a.min(2)>=th)
    lab,n=ndi.label(white)
    edge=set(lab[0,:])|set(lab[-1,:])|set(lab[:,0])|set(lab[:,-1]);edge.discard(0)
    bg=np.isin(lab,list(edge))
    fg=~bg;fg=ndi.binary_opening(fg,iterations=2)
    lab2,n2=ndi.label(fg);sizes=ndi.sum(fg,lab2,range(1,n2+1));fg=lab2==(1+int(np.argmax(sizes)))
    fg=ndi.binary_fill_holes(fg)
    m=Image.fromarray((fg*255).astype('uint8')).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.0))
    rgba=im.copy();rgba.putalpha(m);return rgba.crop(rgba.getbbox())
def comp(prod,out,H=700,bg='/downloads/state/onca_bg.png'):
    b=Image.open(bg).convert('RGB').copy()
    s=min(H/prod.height,760/prod.width);p=prod.resize((round(prod.width*s),round(prod.height*s)),Image.LANCZOS)
    b.paste(p,((1000-p.width)//2,(1000-p.height)//2),p)
    for q in (88,82,76,70,64):
        b.save(out,'JPEG',quality=q,optimize=True)
        if os.path.getsize(out)<195000:break
if __name__=='__main__':
    comp(cut(sys.argv[1]),sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 700)
