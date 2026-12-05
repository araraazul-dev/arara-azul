#!/bin/bash
# merge sweep results into acervo; usage: merge_sweep.sh
export LC_ALL=C.UTF-8
append() { jq -r '.content' "$2" 2>/dev/null | grep -v '^$' | awk -F'\t' -v c="$1" '{printf "%s\t%s\n", c, $0}' >> /tmp/newrows.tsv; }
: > /tmp/newrows.tsv
append lobaopromo /tmp/sw_lobaopromo.json; append lobaopromo /tmp/sw_lob2.json; append lobaopromo /tmp/sw_lob3.json; cat /tmp/sweep_u.tsv >> /tmp/newrows.tsv 2>/dev/null
append gatunopromos /tmp/sw_gatunopromos.json; append pobres /tmp/sw_pobres.json; append urubupromo /tmp/sw_urubupromo.json; append ClubeKotas /tmp/sw_ClubeKotas.json; append promonocontext /tmp/sw_promonocontext.json
sort -u /tmp/newrows.tsv -o /tmp/newrows.tsv
grep -viE 'ZZZ_NO_EXCLUSIONS_ACTIVE' /tmp/newrows.tsv > /tmp/newrows_f.tsv || true
echo "new: $(wc -l < /tmp/newrows_f.tsv)"; cat /tmp/newrows_f.tsv
grep -iE 'brush|lettering|canetinha' /tmp/newrows_f.tsv && echo BRUSHPEN || echo "no brush"
cat /tmp/newrows_f.tsv >> /tmp/rastreio_dia.tsv; sort -u /tmp/rastreio_dia.tsv -o /tmp/rastreio_dia.tsv
awk -F'\t' '{if($2+0>m[$1])m[$1]=$2} END{for(k in m)print k"\t"m[k]}' /tmp/rastreio_dia.tsv | sort > /tmp/last_ids.txt
cat /tmp/last_ids.txt; echo "acervo: $(wc -l < /tmp/rastreio_dia.tsv)"
