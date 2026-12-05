#!/bin/bash
# usage: work.sh TAB START END
L=L-a7we5abz5xxv2pyg2fxn5b4ytzbhel7b
TAB=$1; S=$2; E=$3
for i in $(seq $S $((E-1))); do
  u=$(awk -F'\t' -v n=$i '$1==n{print $2}' /tmp/items.tsv)
  [ -z "$u" ] && continue
  grep -qh "^{\"i\":$i," /tmp/out_*.jsonl 2>/dev/null && continue
  tools cloud_browser navigate --lease-id $L --tab-id $TAB --url "$u" >/dev/null 2>&1
  sleep 2
  r1=$(tools cloud_browser execute-js --lease-id $L --tab-id $TAB --script "const m=document.documentElement.innerHTML.match(/(?:produto\.mercadolivre\.com\.br\/|MLB-?)(\d{8,})/); const a=[...document.querySelectorAll('a')].find(x=>/produto\.mercadolivre/.test(x.href)); return JSON.stringify({mlb:m?m[1]:null, href:a?a.href.split('?')[0]:null, pack:(document.body.innerText.match(/#(\d{10,})/)||[])[1]||null})" --json 2>/dev/null | jq -r .content)
  href=$(echo "$r1" | jq -r '.href // empty' 2>/dev/null)
  sel=""
  if [ -n "$href" ]; then
    tools cloud_browser navigate --lease-id $L --tab-id $TAB --url "$href" >/dev/null 2>&1
    sleep 2
    sel=$(tools cloud_browser execute-js --lease-id $L --tab-id $TAB --script "const t=document.body.innerText; const m=t.match(/(?:Ir para a página do vendedor|Vendido por|Loja oficial)\s*\n?\s*([^\n]+)/); const l=[...document.querySelectorAll('a')].find(a=>/\/pagina\/|\/loja\/|perfil\.mercadolivre/.test(a.href)&&!/categor/.test(a.href)); return JSON.stringify({seller:m?m[1].trim():null, sellerUrl:l?l.href.split('?')[0].split('#')[0]:null, paused:/Anúncio pausado|Publicação finalizada|não está disponível/.test(t)})" --json 2>/dev/null | jq -r .content)
  fi
  echo "{\"i\":$i,\"r1\":${r1:-null},\"sel\":${sel:-null}}" >> /tmp/out_$TAB.jsonl
done
