#!/bin/bash
# usage pub.sh handle
L=L-lqz7sbheit77ufi3tvgzoazm5ki3ilhu; h=$1; url=https://t.me/s/$h; : > /tmp/pubout_$h.jsonl
for p in $(seq 1 14); do
  tools cloud_browser navigate --lease-id $L --tab-id 1 --url "$url" >/dev/null 2>&1; sleep 1.5
  r=$(tools cloud_browser execute-js --lease-id $L --tab-id 1 --script "const ms=[...document.querySelectorAll('.tgme_widget_message')]; const rows=ms.map(m=>({id:m.dataset.post,t:m.querySelector('time')?.getAttribute('datetime'),x:(m.querySelector('.tgme_widget_message_text')?.innerText||'').replace(/\n+/g,' ').slice(0,300),l:[...m.querySelectorAll('.tgme_widget_message_text a')].map(a=>a.href).filter(h=>!/t\.me\/|^tg:/.test(h)).slice(0,3)})); return JSON.stringify({n:ms.length,first:ms[0]?.dataset.post,rows})" --json 2>/dev/null | jq -r .content)
  echo "$r" | jq -c '.rows[]' >> /tmp/pubout_$h.jsonl
  first=$(echo "$r" | jq -r '.first // empty'); [ -z "$first" ] && break
  oldest=$(echo "$r" | jq -r '.rows[0].t'); day=${oldest:0:10}
  [ "$day" \< "2026-12-04" ] && break
  id=${first##*/}; url="https://t.me/s/$h?before=$id"
done
sort -u /tmp/pubout_$h.jsonl -o /tmp/pubout_$h.jsonl; wc -l < /tmp/pubout_$h.jsonl
