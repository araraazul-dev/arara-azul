#!/bin/bash
# scrape public t.me/s pages; args: handle1 handle2 ...
L=$(cat /tmp/tg_lease)
mkdir -p /tmp/tg_seen
for h in "$@"; do
  out=/tmp/tg_$h.jsonl; : > "$out"
  url="https://t.me/s/$h"
  for i in 1 2 3 4 5 6 7 8; do
    tools cloud_browser navigate --lease-id "$L" --tab-id 1 --url "$url" --json >/dev/null 2>&1
    sleep 1
    r=$(tools cloud_browser execute-js --lease-id "$L" --tab-id 1 --json --script-stdin <<'JS'
return [...document.querySelectorAll('.tgme_widget_message[data-post]')].map(m=>({p:m.getAttribute('data-post'),d:m.querySelector('time')?.getAttribute('datetime')||'',t:(m.querySelector('.tgme_widget_message_text')?.innerText||'').replace(/\s+/g,' ').slice(0,400),l:[...m.querySelectorAll('.tgme_widget_message_text a[href]')].map(a=>a.href).filter(x=>!x.includes('t.me')).slice(0,3)}));
JS
)
    echo "$r" | jq -c '.structured[]?' >> "$out"
    old=$(echo "$r" | jq -r '[.structured[]?.d]|min // ""')
    [ -z "$old" ] && break
    case "$old" in 2026-12-05*) ;; *) break;; esac
    oid=$(echo "$r" | jq -r '[.structured[]?.p|split("/")[1]|tonumber]|min // empty')
    [ -z "$oid" ] && break
    url="https://t.me/s/$h?before=$oid"
  done
  sort -u "$out" -o "$out"
  echo "== $h: $(wc -l < "$out") posts scraped, range $(jq -r .d "$out" | sort | sed -n '1p;$p' | tr '\n' ' ')"
done
