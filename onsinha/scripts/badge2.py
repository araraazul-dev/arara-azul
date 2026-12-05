from PIL import Image,ImageDraw,ImageFont,ImageFilter
F='/downloads/state/fonts/'
def mk(src,price,style,out):
    im=Image.open(src).convert('RGBA');W,H=im.size;S=3
    if style=='A': f=ImageFont.truetype('/usr/share/fonts/truetype/quicksand/Quicksand-Medium.ttf',54*S);col=(70,40,20,255);halo=(250,238,215,235);pos='br'
    if style=='B':
        f=ImageFont.truetype(F+'PlayfairDisplay.ttf',58*S);f.set_variation_by_axes([500]);col=(70,40,20,255);halo=(250,238,215,235);pos='tl'
    if style=='C':
        f=ImageFont.truetype(F+'DancingScript.ttf',72*S);f.set_variation_by_axes([600]);col=(255,252,245,255);halo=(60,35,15,200);pos='tr'
    d0=ImageDraw.Draw(Image.new('L',(1,1)));bb=d0.textbbox((0,0),price,font=f);w,h=bb[2]-bb[0],bb[3]-bb[1];m=55*S
    x={'br':W*S-m-w,'tl':m,'tr':W*S-m-w}[pos]-bb[0];y={'br':H*S-m-h,'tl':m,'tr':m}[pos]-bb[1]
    L=Image.new('RGBA',(W*S,H*S),(0,0,0,0));ImageDraw.Draw(L).text((x,y),price,font=f,fill=halo)
    L=L.filter(ImageFilter.GaussianBlur(14*S/ (1.0)));
    G=Image.new('RGBA',(W*S,H*S),(0,0,0,0));ImageDraw.Draw(G).text((x,y),price,font=f,fill=halo);G=G.filter(ImageFilter.GaussianBlur(7*S))
    T=Image.new('RGBA',(W*S,H*S),(0,0,0,0));ImageDraw.Draw(T).text((x,y),price,font=f,fill=col)
    big=im.resize((W*S,H*S),Image.LANCZOS);big.alpha_composite(L);big.alpha_composite(G);big.alpha_composite(T)
    big.resize((W,H),Image.LANCZOS).convert('RGB').save(out,quality=93)
for s in 'ABC': mk('hr/f_cerave.jpg','r$79,65',s,f'hr/min_{s}.jpg')
