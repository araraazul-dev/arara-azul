const m=document.querySelector("#main");
let sc=m.querySelector("[data-id]"); while(sc && !(sc.scrollHeight>sc.clientHeight+50 && /auto|scroll/.test(getComputedStyle(sc).overflowY))) sc=sc.parentElement;
window.__got=window.__got||{};
const grab=()=>{ for(const r of m.querySelectorAll("[data-id]")){ const id=r.getAttribute("data-id"); const pre=r.querySelector("[data-pre-plain-text]"); const key=id; if(!window.__got[key]) window.__got[key]={t:(pre?pre.getAttribute("data-pre-plain-text"):""), x:r.innerText.slice(0,600), links:[...r.querySelectorAll("a[href]")].map(a=>a.href).slice(0,3)}; } };
const sep=()=>[...m.querySelectorAll("div")].some(d=>d.children.length==0 && /^(YESTERDAY|Yesterday|ONTEM)$/.test(d.innerText.trim()));
return (async()=>{ let stuck=0, last=-1; for(let i=0;i<200;i++){ grab(); if(sep()) break; sc.scrollTop=0; await new Promise(r=>setTimeout(r,900)); if(sc.scrollHeight===last){stuck++; if(stuck>4)break;} else stuck=0; last=sc.scrollHeight; } grab(); return {n:Object.keys(window.__got).length, i:0, sepfound:sep()}; })();
