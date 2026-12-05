#!/usr/bin/env python3
# Checklist visual com zoom para midia nova/alterada do grupo onsinhafavs.
# Roda depois do rendercheck.py. Para cada post da janela cuja FOTO MUDOU (sha1)
# desde a ultima verificacao aprovada, executa:
#  (1) BURACO BRANCO: comps internos lisos quase-brancos (lum>235,spread<22,std<8,
#      sem tocar borda, area>=300) = candidatos a vidro/laco/interior de alca
#      preenchido de branco em vez de onca. Centroides aprovados (white_ok) pulam.
#  (2) VIDRO REGISTRADO (viz_glass.json): regioes que DEVEM mostrar onca atraves
#      do vidro -> frac. de pixels cor-de-onca >= 4% senao flag "vidro branco".
#  (3) TAMPA REGISTRADA (viz_glass.json "lids"): regioes que devem ser opacas
#      (bambu/produto) -> frac. de pixels quase-brancos <= 35% senao flag.
# Gera crops de zoom em /tmp/viz/ para revisao do agente. Saida JSON no stdout.
import json, re, os, sys, time, urllib.request, hashlib, io
import numpy as np
from PIL import Image
from scipy import ndimage

STATE='/downloads/state/viz_state.json'
GLASS='/downloads/state/viz_glass.json'
ONCA='/downloads/state/onca_bg.png'
OUTDIR='/tmp/viz'
UA={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36'}
GRUPO='onsinhafavs'
sys.path.insert(0,'/downloads/state')
from rendercheck import load_posts, fetch

os.makedirs(OUTDIR, exist_ok=True)

def oncaish(px):
    r,g,b = px[...,0],px[...,1],px[...,2]
    return (r>120)&(r<220)&(g>95)&(g<190)&(b>70)&(b<170)&(r>b+25)

def load_photo(url):
    req=urllib.request.Request(url, headers=UA)
    d=urllib.request.urlopen(req,timeout=30).read()
    return d, Image.open(io.BytesIO(d)).convert('RGB')

def main():
    window=int(sys.argv[1]) if len(sys.argv)>1 else 22
    posts=load_posts()
    maxid=max(posts)
    sel=[posts[i] for i in sorted(posts) if i>=maxid-window+1]
    try: st=json.load(open(STATE))
    except Exception: st={}
    try: glass=json.load(open(GLASS))
    except Exception: glass={}
    report=[]
    for p in sel:
        pid=str(p['id'])
        h=fetch(f'https://t.me/{GRUPO}/{pid}?embed=1')
        if not h: continue
        pm=re.search(r"tgme_widget_message_photo_wrap[^>]*background-image:url\('([^']+)'\)",h)
        if not pm: continue
        url=pm.group(1)
        if url.startswith('//'): url='https:'+url
        try:
            raw,img=load_photo(url)
        except Exception as e:
            report.append({'id':pid,'flag':'foto nao baixa','detail':str(e)[:60]}); continue
        sha=hashlib.sha1(raw).hexdigest()
        prev=st.get(pid,{})
        if prev.get('sha1')==sha and prev.get('verdict')=='ok':
            continue  # ja verificado, sem mudanca
        scale=img.width/1000.0  # regioes do viz_glass sao em coords 1000x1000
        bg=np.asarray(Image.open(ONCA).convert('RGB').resize((img.width,img.height))).astype(float)
        im=np.asarray(img).astype(float)
        lum=im.mean(2); spread=im.max(2)-im.min(2); std=im.std(2)
        flags=[]
        # (1) buracos brancos internos
        cand=(lum>235)&(spread<22)&(std<8)
        lab,n=ndimage.label(cand)
        border=set(np.unique(np.concatenate([lab[0,:],lab[-1,:],lab[:,0],lab[:,-1]])))-{0}
        sizes=ndimage.sum(np.ones_like(lab),lab,range(1,n+1))
        ok_centroids=[tuple(c) for c in prev.get('white_ok',[])]
        new_white=[]
        for i in range(1,n+1):
            if i in border or sizes[i-1]<300: continue
            ys,xs=np.where(lab==i)
            cx,cy=int(xs.mean()),int(ys.mean())
            if any(abs(cx-ox)<40 and abs(cy-oy)<40 for ox,oy in ok_centroids): continue
            new_white.append((cx,cy,int(sizes[i-1])))
            x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max()
            pad=25
            img.crop((max(0,x0-pad),max(0,y0-pad),min(img.width,x1+pad),min(img.height,y1+pad))).save(f'{OUTDIR}/{pid}_white_{cx}_{cy}.png')
        if new_white:
            flags.append({'tipo':'branco_interno','comps':new_white})
        # (2)+(3) regioes registradas (vidro/tampa)
        reg=glass.get(pid)
        if reg:
            bglum = bg.mean(2)
            for j,(x0,y0,x1,y1) in enumerate(reg.get('glass',[])):
                x0,y0,x1,y1=[int(round(v*scale)) for v in (x0,y0,x1,y1)]
                crop=im[y0:y1,x0:x1]
                if crop.size==0: continue
                a=crop.mean(2).ravel(); b=bglum[y0:y1,x0:x1].ravel()
                corr=float(np.corrcoef(a,b)[0,1]) if a.std()>=1 else 0.0
                mlum=float(a.mean())
                if corr<0.12 and mlum>200:
                    flags.append({'tipo':'vidro_branco','regiao':[x0,y0,x1,y1],'corr':round(corr,3),'lum':round(mlum,1)})
                    img.crop((x0,y0,x1,y1)).save(f'{OUTDIR}/{pid}_glass_{j}.png')
            for j,(x0,y0,x1,y1) in enumerate(reg.get('lids',[])):
                x0,y0,x1,y1=[int(round(v*scale)) for v in (x0,y0,x1,y1)]
                crop=im[y0:y1,x0:x1]
                if crop.size==0: continue
                a=crop.mean(2).ravel(); b=bglum[y0:y1,x0:x1].ravel()
                cbg=float(np.corrcoef(a,b)[0,1]) if a.std()>=1 else 0.0
                whiteness=float(((crop.mean(2)>235)&((crop.max(2)-crop.min(2))<22)).mean())
                if cbg>0.5 or whiteness>0.35:
                    flags.append({'tipo':'tampa_sumiu','regiao':[x0,y0,x1,y1],'corr_bg':round(cbg,3),'white_frac':round(whiteness,3)})
                    img.crop((x0,y0,x1,y1)).save(f'{OUTDIR}/{pid}_lid_{j}.png')
        entry={'sha1':sha,'ts':time.strftime('%H:%M')}
        if flags:
            entry['verdict']='flagged'; entry['flags']=flags
            entry['white_ok']=prev.get('white_ok',[])
            report.append({'id':pid,'flags':flags})
        else:
            entry['verdict']='ok'; entry['white_ok']=prev.get('white_ok',[])
        st[pid]=entry
        time.sleep(0.15)
    json.dump(st,open(STATE,'w'),ensure_ascii=False,indent=1)
    print(json.dumps({'analisados':[r['id'] for r in report],'flags':report},ensure_ascii=False))

if __name__=='__main__':
    main()
