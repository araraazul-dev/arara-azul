from PIL import Image,ImageDraw,ImageFont
F='/downloads/state/fonts/'
DARK=(48,26,10)
def font(style,size):
    n,w={'A':('InterTight.ttf',300),'B':('InterTight.ttf',400),'C':('InterTight.ttf',300)}[style]
    f=ImageFont.truetype(F+n,size);f.set_variation_by_axes([w]);return f
def tag(src,new,ref,style,out,box=None):
    im=Image.open(src).convert('RGB');W,H=im.size;S=3
    big=im.resize((W*S,H*S),Image.LANCZOS);d=ImageDraw.Draw(big)
    sn={'A':82,'B':88,'C':84}[style]*S;sr={'A':46,'B':50,'C':48}[style]*S
    fn,fr=font(style,sn),font(style,sr)
    items=[]
    if ref:items.append((ref,fr,True))
    items.append((new,fn,False))
    ms=[(d.textbbox((0,0),t,font=f),st,t,f) for t,f,st in items]
    gap=12*S;tw=max(b[2]-b[0] for b,_,_,_ in ms);th=sum(b[3]-b[1] for b,_,_,_ in ms)+gap*(len(ms)-1);m=48*S
    pos={'A':'br','B':'tl','C':'tr'}[style];pad=22*S
    if pos=='br':x0=W*S-m-tw;y0=H*S-m-th
    elif pos=='tl':x0=m;y0=m
    else:x0=W*S-m-tw;y0=m
    if style=='B': d.rounded_rectangle((x0-pad,y0-pad,x0+tw+pad,y0+th+pad),14*S,fill=(250,240,222))
    if style=='C': d.rectangle((x0-pad,y0-pad,x0+tw+pad,y0+th+pad),fill=(214,182,138))
    col=DARK
    y=y0
    for b,st,t,f in ms:
        w,h=b[2]-b[0],b[3]-b[1]
        x=x0 if style=='B' else x0+tw-w
        c=tuple(int(v*0.55+ (210 if style!='C' else 235)*0.45) for v in col) if False else col
        d.text((x-b[0],y-b[1]),t,font=f,fill=c)
        if st:d.line((x,y+h*0.55,x+w,y+h*0.55),fill=c,width=4*S)
        y+=h+gap
    big.resize((W,H),Image.LANCZOS).save(out,quality=94)
if __name__=='__main__':
    for s in 'ABC': tag('hr/f_cerave.jpg','r$79,65','r$91,99',s,f'hr/min5_{s}.jpg')
