import numpy as np,random
from PIL import Image
def make(size=1000,seed=3):
    random.seed(seed)
    src=np.asarray(Image.open('/downloads/state/onca_strip.png').convert('RGB'),dtype=float)  # 350x1000 limpa
    H,W,_=src.shape
    P=340;O=45;step=P-O
    out=np.zeros((size+P,size+P,3));wsum=np.zeros((size+P,size+P,1))
    ramp=np.minimum(np.arange(P)+1,np.arange(P)[::-1]+1).astype(float);ramp=np.minimum(ramp/O,1)
    w2=(ramp[:,None]*ramp[None,:])[:,:,None]
    for y in range(0,size,step):
        for x in range(0,size,step):
            sy=random.randint(0,H-P);sx=random.randint(0,W-P)
            out[y:y+P,x:x+P]+=src[sy:sy+P,sx:sx+P]*w2;wsum[y:y+P,x:x+P]+=w2
    return Image.fromarray(np.clip(out[:size,:size]/wsum[:size,:size],0,255).astype('uint8'))
if __name__=='__main__': make().save('/downloads/state/onca_bg.png')
