const min = MINID;
const out=[];
document.querySelectorAll('.tgme_widget_message').forEach(m=>{
  const dp=m.getAttribute('data-post')||'';
  const id=parseInt(dp.split('/').pop()||'0',10);
  if(id<=min) return;
  const t=m.querySelector('time');
  const ts=t?t.getAttribute('datetime'):'';
  const tx=m.querySelector('.tgme_widget_message_text');
  let txt=tx?tx.innerText:'';
  txt=txt.replace(/\n/g,' ').replace(/https?:\/\/\S+/g,'').replace(/\t/g,' ').slice(0,400);
  let link='';
  const a=tx?tx.querySelectorAll('a'):[];
  for(const x of a){const h=x.href||'';if(h&&!/t\.me|promo\.clubek/.test(h)){link=h;break;}}
  out.push(id+'\t'+ts+'\t'+txt+'\t'+link);
});
return out.join('\n');
