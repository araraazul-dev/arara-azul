L=L-vekzom4zqrehshrkga56mlsf4vtd6cri
tools cloud_browser execute-js --lease-id $L --script "$(cat /tmp/scrape.js)" >/dev/null
for i in $(seq 1 11); do sleep 10; d=$(tools cloud_browser execute-js --lease-id $L --script "return window.__done" --json | jq -r .structured); [ "$d" = true ] && break; done
tools cloud_browser execute-js --lease-id $L --script "return {title:document.querySelector('.MiddleHeader')?.innerText.split('\n')[0],n:Object.keys(window.__acc).length,done:window.__done, posts:Object.entries(window.__acc).map(([k,v])=>k.replace('message-','')+'|'+v.t.replace(/Anúncio.*$/,'').replace(/\s+/g,' ').slice(0,170)+'|'+(v.l[0]||''))}" --json | jq -r '.structured|"\(.title) n=\(.n) done=\(.done)",.posts[]' > /tmp/$1.txt
head -1 /tmp/$1.txt
