#!/bin/bash
# 5-min check: latest page of each public channel, diff vs seen, new -> /tmp/tg_new.txt
L=$(cat /tmp/tg_lease 2>/dev/null)
alive=""
[ -n "$L" ] && alive=$(tools cloud_browser execute-js --lease-id "$L" --tab-id 1 --script "return location.href" --json 2>/dev/null | jq -r '.structured // .content // ""')
if [ -z "$alive" ]; then
  L=$(tools cloud_browser_scheduler acquire --config config-b --no-save-cookies --task-description "read public Telegram promo channel pages, no login" --url https://t.me/s/urubupromo --json 2>/dev/null | jq -r .lease_id)
  [ -z "$L" ] || [ "$L" = null ] && { echo "ACQUIRE_FAILED"; exit 1; }
  echo "$L" > /tmp/tg_lease
fi
: > /tmp/tg_new.jsonl
for h in urubupromo gatunopromos ClubeKotas lobaopromo pobres promonocontext; do
  tools cloud_browser navigate --lease-id "$L" --tab-id 1 --url "https://t.me/s/$h" --json >/dev/null 2>&1
  sleep 1
  r=$(tools cloud_browser execute-js --lease-id "$L" --tab-id 1 --json --script-stdin <<'JS'
return [...document.querySelectorAll('.tgme_widget_message[data-post]')].map(m=>({p:m.getAttribute('data-post'),d:m.querySelector('time')?.getAttribute('datetime')||'',t:(m.querySelector('.tgme_widget_message_text')?.innerText||'').replace(/\s+/g,' ').slice(0,400),l:[...m.querySelectorAll('.tgme_widget_message_text a[href]')].map(a=>a.href).filter(x=>!x.includes('t.me')).slice(0,3)}));
JS
)
  echo "$r" | jq -c '.structured[]?' > /tmp/tg_page.jsonl
  jq -r .p /tmp/tg_page.jsonl | grep -vFx -f /tmp/tg_seen_all.txt > /tmp/tg_newids.txt 2>/dev/null
  if [ -s /tmp/tg_newids.txt ]; then
    jq -R . /tmp/tg_newids.txt > /tmp/tg_newids.json
    jq -c --slurpfile ids /tmp/tg_newids.json '.p as $p | select($ids | index($p))' /tmp/tg_page.jsonl >> /tmp/tg_new.jsonl
    cat /tmp/tg_newids.txt >> /tmp/tg_seen_all.txt
  fi
done
sort -u /tmp/tg_seen_all.txt -o /tmp/tg_seen_all.txt
n=$(wc -l < /tmp/tg_new.jsonl)
echo "NEW=$n"
