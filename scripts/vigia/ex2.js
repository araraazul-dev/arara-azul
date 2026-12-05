const t=document.body.innerText.replace(/\s+/g,' ');
const m=t.match(/(Por [A-Za-zÀ-ú ]{2,30})? ?R\$ ?[\d\., ]+ ?\d{2}[^A-Za-z]{0,80}/g)||[];
const seller=(t.match(/Por ([A-Za-zÀ-ú& ]{2,40})/)||[])[1]||'';
const links=[...document.querySelectorAll('a')].map(a=>a.href).filter(h=>/\/p\/MLB|\/up\/MLBU|produto\.mercadolivre/.test(h));
return JSON.stringify({seller, prices:(m||[]).slice(0,6), link:(links[0]||'').split('?')[0]});
