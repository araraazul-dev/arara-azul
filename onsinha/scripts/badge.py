from PIL import Image,ImageDraw,ImageFont,ImageFilter
F='/downloads/state/fonts/'
def font(n,s,var=None):
    f=ImageFont.truetype(F+n,s)
    if var:
        try:f.set_variation_by_axes(var)
        except Exception:pass
    return f
def badge(src,price,style,out):
    im=Image.open(src).convert('RGB');W,H=im.size;S=3
    L=Image.new('RGBA',(W*S,H*S),(0,0,0,0));d=ImageDraw.Draw(L)
    t=price
    if style=='A':   # pílula Pacifico, canto sup. direito
        f=font('Pacifico-Regular.ttf',78*S);bb=d.textbbox((0,0),t,font=f);w,h=bb[2]-bb[0],bb[3]-bb[1]
        pw,ph=w+80*S,h+70*S;x1=W*S-40*S;y0=40*S;x0=x1-pw;y1=y0+ph
        d.rounded_rectangle((x0+6*S,y0+8*S,x1+6*S,y1+8*S),ph//2,fill=(60,35,15,70))
        d.rounded_rectangle((x0,y0,x1,y1),ph//2,fill=(92,56,30,255))
        d.rounded_rectangle((x0+9*S,y0+9*S,x1-9*S,y1-9*S),ph//2-9*S,outline=(240,205,140,255),width=3*S)
        d.text(((x0+x1)//2-w//2-bb[0],(y0+y1)//2-h//2-bb[1]),t,font=f,fill=(255,243,222,255))
    if style=='B':   # selo redondo Fredoka, canto inf. esquerdo
        f=font('Fredoka.ttf',70*S,[700,100]);bb=d.textbbox((0,0),t,font=f);w,h=bb[2]-bb[0],bb[3]-bb[1]
        r=int(w//2+40*S);cx=40*S+r;cy=H*S-40*S-r
        d.ellipse((cx-r+6*S,cy-r+8*S,cx+r+6*S,cy+r+8*S),fill=(60,35,15,70))
        d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(201,98,62,255))
        d.ellipse((cx-r+14*S,cy-r+14*S,cx+r-14*S,cy+r-14*S),outline=(255,240,220,255),width=4*S)
        d.text((cx-w//2-bb[0],cy-h//2-bb[1]),t,font=f,fill=(255,250,240,255))
    if style=='C':   # etiqueta serifada Playfair, canto sup. esquerdo
        f=font('PlayfairDisplay.ttf',84*S,[800]);bb=d.textbbox((0,0),t,font=f);w,h=bb[2]-bb[0],bb[3]-bb[1]
        x0=40*S;y0=40*S;x1=x0+w+84*S;y1=y0+h+64*S
        d.rounded_rectangle((x0+6*S,y0+8*S,x1+6*S,y1+8*S),26*S,fill=(60,35,15,70))
        d.rounded_rectangle((x0,y0,x1,y1),26*S,fill=(255,247,232,255),outline=(122,78,40,255),width=6*S)
        d.rounded_rectangle((x0+14*S,y0+14*S,x1-14*S,y1-14*S),16*S,outline=(196,152,92,255),width=2*S)
        d.text((x0+(x1-x0)//2-w//2-bb[0],y0+(y1-y0)//2-h//2-bb[1]),t,font=f,fill=(92,52,24,255))
    L=L.resize((W,H),Image.LANCZOS);im=im.convert('RGBA');im.alpha_composite(L);im.convert('RGB').save(out,quality=93)
if __name__=='__main__':
    for s in 'ABC': badge('hr/f_cerave.jpg','r$79,65',s,f'hr/badge_{s}.jpg')
