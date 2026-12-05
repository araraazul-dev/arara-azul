# selo(src, novo, ref=None, out=...) : preço no canto superior esquerdo. Rammetto One, sem sombra, riscado menor + novo maior.
from PIL import Image,ImageDraw,ImageFont
FONT='/downloads/state/fonts/RammettoOne-Regular.ttf'
COR=(107,64,28)  # #6B401C (aguardando aprovação da cor)
def fmt(v): return 'r$'+f'{v:,.2f}'.replace(',','X').replace('.',',').replace('X','.')
def selo(src,novo,ref=None,out=None,col=COR,sz=60):
    im=Image.open(src).convert('RGB');W,H=im.size;S=3
    big=im.resize((W*S,H*S),Image.LANCZOS);d=ImageDraw.Draw(big)
    items=[]
    if ref: items.append((fmt(ref),ImageFont.truetype(FONT,int(sz*.58)*S),True))
    items.append((fmt(novo),ImageFont.truetype(FONT,sz*S),False))
    y=m=48*S
    for t,fo,st in items:
        b=d.textbbox((0,0),t,font=fo);w,h=b[2]-b[0],b[3]-b[1]
        d.text((m-b[0],y-b[1]),t,font=fo,fill=col)
        if st:d.line((m,y+h*0.55,m+w,y+h*0.55),fill=col,width=4*S)
        y+=h+14*S
    r=big.resize((W,H),Image.LANCZOS)
    if out: r.save(out,quality=94)
    return r

import numpy as np
from PIL import ImageFilter
from scipy import ndimage as ndi
def aplicar(base,novo,ref=None,out=None,sz=60,maxh=None,bg='/downloads/state/onca_bg.png'):
    """Foto final: produto sobre a onça + selo canto sup. esq. Regras dela: valor nunca sobre o produto;
    finos/altos: pouca margem sup.; proporção ~quadrada: reduzir bem; pequenos (maxh): menores."""
    im=Image.open(base).convert('RGB');W,H=im.size
    bgi=Image.open(bg).convert('RGB').resize((W,H))
    a=np.array(im).astype(int);b=np.array(bgi).astype(int)
    m=np.abs(a-b).max(2)>14
    m=ndi.binary_opening(m,iterations=1);m=ndi.binary_closing(m,iterations=3);m=ndi.binary_fill_holes(m)
    lab,n=ndi.label(m)
    if n>1:
        sizes=ndi.sum(m,lab,range(1,n+1));keep=[i+1 for i,s_ in enumerate(sizes) if s_>0.15*sizes.max()];m=np.isin(lab,keep)
    ys,xs=np.where(m);x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max()
    alpha=Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.GaussianBlur(0.7))
    prod=im.copy();prod.putalpha(alpha);prod=prod.crop((x0,y0,x1+1,y1+1))
    pw,ph=prod.size;asp=ph/pw
    box_r=48+int(sz*5.6)+20;box_b=48+int(sz*.58)+14+sz+20
    if asp>=1.7: hmax=780;wmax=700
    elif asp<1.25: hmax=wmax=720
    else: hmax=760;wmax=720
    if maxh: hmax=min(hmax,maxh)
    s=min(hmax/ph,wmax/pw,1.0)
    nw,nh=round(pw*s),round(ph*s)
    left=(W-nw)//2
    if left<box_r:   # pode encostar no selo: fica abaixo dele
        top_min=box_b+20
    else: top_min=40
    y=max(top_min,H//2-nh//2)
    if y+nh>H-40:y=H-40-nh
    p=prod.resize((nw,nh),Image.LANCZOS)
    res=bgi.copy();res.paste(p,(left,y),p)
    tmp=out+'.tmp.jpg';res.save(tmp,quality=95)
    selo(tmp,novo,ref,out,sz=sz)
    return (s,asp,y)
