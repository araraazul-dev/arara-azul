const name=NAME;
const it=[...document.querySelectorAll('.ListItem.Chat, .chat-item-clickable')].find(x=>x.innerText.toLowerCase().includes(name));
if(!it) return 'notfound';
(it.querySelector('.ListItem-button')||it).click();
await new Promise(r=>setTimeout(r,3000));
const ml=document.querySelector('.MessageList');
for(let i=0;i<8;i++){ml.scrollTop=ml.scrollHeight;await new Promise(r=>setTimeout(r,1200));}
return [...document.querySelectorAll('.message-date-group')].map(g=>g.querySelector('.sticky-date')?.innerText+':'+g.querySelectorAll('.Message').length).join(',')+' '+document.querySelector('.MiddleHeader')?.innerText.split('\n')[0];
