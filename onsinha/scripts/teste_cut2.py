# teste do recorte em casos criticos: alca com furo, rotulo branco, produto branco, vidro. Saida: /tmp/teste_cut2.jpg (olhar em zoom)
import sys;sys.path.insert(0,'/downloads/state')
from PIL import Image,ImageDraw
from cut2 import cut,comp
def mk(kind):
    im=Image.new('RGB',(600,600),'white');d=ImageDraw.Draw(im)
    if kind=='alca':
        d.rounded_rectangle((150,200,450,500),30,fill=(30,60,160)); d.ellipse((380,120,540,380),outline=(30,60,160),width=28)
    if kind=='rotulo':
        d.rounded_rectangle((200,100,400,520),30,fill=(200,30,30)); d.rectangle((225,250,375,400),fill=(255,255,255))
    if kind=='branco':
        d.rounded_rectangle((200,100,400,520),40,fill=(244,244,244),outline=(190,190,190),width=6); d.ellipse((250,150,350,200),fill=(215,215,215))
    if kind=='vidro':
        d.rounded_rectangle((200,150,400,520),20,fill=(225,238,242),outline=(120,150,160),width=6); d.rectangle((215,300,385,500),fill=(205,225,232))
    return im
out=Image.new('RGB',(4000,1000))
for i,k in enumerate(['alca','rotulo','branco','vidro']):
    p=f'/tmp/t_{k}.png';mk(k).save(p)
    for j,h in enumerate((True,)):
        r=cut(p,th=250,holes=h);comp(r,f'/tmp/t_{k}_o.jpg');out.paste(Image.open(f'/tmp/t_{k}_o.jpg'),(i*1000,0))
out.resize((2000,500)).save('/tmp/teste_cut2.jpg')
