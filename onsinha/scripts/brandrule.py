import csv,re,os,sys,glob
BRANDS="gran plus|golden|premier|isdin|eucerin|la roche|cerave|cetaphil|avene|vichy|bioderma|neutrogena|nivea|loreal|elseve|pantene|garnier|dove|jello|mandiocat|growth|max titanium|nike|mizuno|puma|adidas|olympikus|havaianas|soundcore|aoc|samsung|xiaomi|jbl|philco|mondial|oster|electrolux|brae|wella|kerastase|natura|avon|maybelline|vult|ruby rose|boca rosa|elseve".split("|")
def brand_of(t):
    t=t.lower()
    pub="gato" if re.search(r"gat[oa]|sachê|sache",t) else ("cao" if re.search(r"cães|caes|cão|cao|cachorr",t) else "")
    for b in BRANDS:
        if b in t: return b+("/"+pub if pub else "")
def check_brand(cap):
    m=re.search(r"☆ ([^<]+)<",cap)
    if not m: return
    b=brand_of(m.group(1))
    if not b or os.environ.get("ALLOW_BRAND")=="1": return
    f=sorted(glob.glob("/downloads/state/v2/titulos_hoje_*.csv"))[-1]
    for r in csv.DictReader(open(f)):
        if brand_of(r["titulo"])==b:
            print("BLOQUEADO: marca '%s' ja postada hoje (msg %s). Regra: max 1 post por marca por dia."%(b,r["msg_id"]));sys.exit(3)
