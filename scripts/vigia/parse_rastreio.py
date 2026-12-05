import re, csv, sys, unicodedata
from datetime import datetime

EXCL = re.compile(r'perfume|parfum|fragr[aâ]nc|body ?splash|col[oô]nia|eau de|natura|botic[aá]rio|\bedt\b|\bedp\b|desodorante [aá]rabe|malbec|lattafa|asad', re.I)

LOJA_DOM = [
 (re.compile(r'meli\.la|mercadolivre', re.I), 'Mercado Livre'),
 (re.compile(r'amzlink|amzn|amazn|link\.amazon|amazon', re.I), 'Amazon'),
 (re.compile(r'shopee', re.I), 'Shopee'),
 (re.compile(r'magazinevoce|magalu|magazineluiza|ga\.ma', re.I), 'Magalu'),
 (re.compile(r'aliexpress', re.I), 'AliExpress'),
 (re.compile(r'shein', re.I), 'SHEIN'),
 (re.compile(r'tidd\.ly', re.I), 'Americanas/Submarino?'),
 (re.compile(r'beacons\.ai', re.I), '(link agregador)'),
]

CATS = [
 ('suplementos', r'whey|creatina|pr[ée][ -]treino|bcaa|glutamina|hipercal|col[aá]geno|[ôo]mega ?3|multivitam|vitamina|melatonina|albumina|prote[íi]na|cafe[íi]na|magn[ée]sio|suplemento|isopor t[ée]rmico de whey'),
 ('bebidas', r'cerveja|vinho|whisk|gin |vodka|energ[ée]tico|refrigerante|coca-cola|heineken|stella|budweiser|corona|brahma|skol|itaipava|red bull|monster|campari|aperol|espumante|suco'),
 ('games', r'jogo ps|jogo xbox|jogo nintendo|ps5|playstation|xbox|nintendo|switch|steam|gift card|game pass|dualsense|cadeira gamer|controle (?:de )?(?:ps|xbox)'),
 ('eletrônicos', r'realme|poco|redmi|fone|headset|earbuds|mouse|teclado|monitor|smart ?tv|\btv\b|smartphone|celular|iphone|galaxy|smartwatch|caixa de som|soundbar|notebook|macbook|\bssd\b|placa de v[íi]deo|rtx|processador|c[aâ]mera|drone|carregador|cabo |tablet|ipad|kindle|console|controle|microfone|webcam|alexa|echo dot|fire tv|chromecast|projetor|impressora|roteador|pen drive|cart[aã]o de mem[óo]ria|mem[óo]ria ram|gabinete|nobreak|ring light|trip[ée]|l[aâ]mpada|fechadura digital|campainha|fone de ouvido'),
 ('eletrodomésticos', r'air ?fryer|fritadeira|geladeira|refrigerador|fog[aã]o|cooktop|micro-?ondas|lavadora|lava e seca|m[aá]quina de lavar|aspirador|ventilador|ar[- ]condicionado|climatizador|aquecedor|liquidificador|batedeira|cafeteira|panela de arroz|panela el[ée]trica|purificador|ferro de passar|secador de cabelo|chapinha|modelador|barbeador|depilador|cortar cabelo|multiprocessador|sanduicheira|grill|torradeira|mixer|lava-lou[cç]as|umidificador|\bmop\b|\bwap\b|freezer|cervejeira|frigobar|coifa'),
 ('beleza/cuidados', r'creme|shampoo|condicionador|protetor solar|skincare|s[ée]rum|hidratante|maquiagem|batom|r[íi]mel|m[aá]scara facial|sabonete|esfoliante|t[ôo]nico|pincel|blush|paleta|gloss|delineador|esmalte|leave-in|[óo]leo capilar|m[aá]scara capilar|progressiva|tintura|gillette|l[aâ]mina|desodorante|antitranspirante|pasta de dente|escova de dente|enxaguante|fio dental|lola cosmetics|nivea|protetor labial|demaquilante|base l[íi]quida|corretivo'),
 ('mercado/mercearia', r'caf[ée]|azeite|arroz|feij[aã]o|leite |chocolate|biscoito|molho|macarr[aã]o|a[cç][uú]car|granola|aveia|ch[aá] |achocolatado|nutella|pipoca|snack|barra de cereal|tempero|ketchup|maionese|atum|mel |panettone|waffer|wafer|bala |doce|salgadinho|doritos|ruffles|amendoim|castanha|melissa'),
 ('saúde', r'term[ôo]metro|ox[íi]metro|aparelho de press[aã]o|m[aá]scara kn|teste de|curativo|nebulizador|massageador|[aá]lcool|soro fisiol|anticoncepcional'),
 ('esporte/academia', r'halter|anilha|barra fixa|kettlebell|esteira|bike ergom|bicicleta ergom|el[íi]ptico|corda de pular|colchonete|tapete de yoga|faixa el[aá]stica|luva de boxe|kimono|skate|patins|bola de|camisa de time|supino|muscula[cç][aã]o|regata cavada|top fitness|legging|conjunto fitness|chuteira|garrafa de [aá]gua squeeze'),
 ('moda/vestuário', r'camiseta|camisa|cal[cç]a|short|bermuda|vestido|saia|blusa|moletom|jaqueta|casaco|corta[- ]vento|t[êe]nis|chinelo|sand[aá]lia|bota|sapato|sapat[êe]nis|meia|cueca|calcinha|suti[aã]|lingerie|pijama|biqu[íi]ni|mai[ôo]|sunga|regata|cropped|bon[ée]|mochila|bolsa|carteira|cinto|[óo]culos de sol|rel[óo]gio|colar|brinco|pulseira|anel|havaianas|moleton'),
 ('brinquedos', r'lego|brinquedo|boneca|boneco|barbie|hot wheels|tabuleiro|banco imobili[aá]rio|quebra-cabe[cç]a|pel[úu]cia|nerf|massinha|patinete|carrinho de controle|uno '),
 ('livros/papelaria', r'livro|mang[aá]|quadrinhos|\bhq\b|caderno|caneta|l[aá]pis|marca texto|planner|agenda 20'),
 ('pet', r'ra[cç][aã]o|arranhador|areia (?:para |de )?gato|coleira|tapete higi[êe]nico|sach[êe] (?:para )?(?:gato|c[ãa]o)|petisco (?:para )?(?:gato|c[ãa]o|cachorro)|cama pet|gato|cachorro'),
 ('bebê', r'fralda|mamadeira|chupeta|carrinho de beb[êe]|cadeirinha|ber[cç]o|bab[aá] eletr[ôo]nica|assadura|len[cç]o umedecido'),
 ('ferramentas', r'furadeira|parafusadeira|serra |esmerilhadeira|lixadeira|kit ferramentas|alicate|martelo|trena|solda|compressor|alta press[aã]o|gerador'),
 ('automotivo', r'pneu|[óo]leo lubrificante|bateria automotiva|multim[íi]dia|c[aâ]mera de r[ée]'),
 ('móveis', r'sof[aá]|cadeira de escrit[óo]rio|escrivaninha|guarda-roupa|\brack\b|colch[aã]o|cama box|beliche|criado|estante|arm[aá]rio|puff|banqueta|mesa de jantar|mesa de escrit[óo]rio|painel (?:para )?tv'),
 ('casa/cozinha', r'omo |amaciante|sab[aã]o|lava-roupas|detergente|desinfetante|multiuso|[aá]gua sanit[aá]ria|torneira|esponja de a[cç]o|limpa vidros|veja|lysoform|panela|frigideira|pote|jogo de cama|len[cç]ol|travesseiro|toalha|cobertor|edredom|manta |organizador|lixeira|marmita|garrafa t[ée]rmica|copo t[ée]rmico|t[aá]bua|faca|talheres|pratos|tapete|cortina|almofada|espelho|lumin[aá]ria|abajur|churrasqueira|piscina|rede de descanso|cadeira de praia|guarda-sol|cooler|caixa t[ée]rmica|vassoura|rodo|balde|escada|cofre|formas? de|assadeira|prensa francesa|moedor'),
 ('cupons/serviços', r'^cupom|cashback|assinatura|disney\+|netflix|spotify|amazon prime|ifood|uber'),
]
CATS = [(n, re.compile(p, re.I)) for n, p in CATS]

BRANDS = sorted(['Nike','Adidas','Puma','Vans','Olympikus','Mizuno','Asics','Fila','New Balance','Under Armour','Lacoste','Samsung','LG','Apple','Xiaomi','Motorola','JBL','Sony','Philips','Philco','Mondial','Electrolux','Brastemp','Consul','Oster','Britânia','Cadence','Arno','Black+Decker','DeWalt','Bosch','Makita','Tramontina','Stanley','Growth','Max Titanium','Integralmédica','Dux','Probiótica','Darkness','Dark Lab','Fini','Nivea','Dove','Rexona','Lola Cosmetics','Granado','Maybelline','Vult','LEGO','Hot Wheels','Colgate','Oral-B','Gillette','Pampers','Huggies','Heineken','Budweiser','Corona','Red Bull','Monster','Coca-Cola','Nutella','Kinder','Lacta','Logitech','Razer','HyperX','Corsair','Redragon','Dell','HP','Lenovo','Acer','Asus','Multilaser','Kingston','SanDisk','WD','Seagate','Intel','AMD','TP-Link','Intelbras','Elgin','TCL','AOC','Mor','Karcher','WAP','Havaianas','Melissa','Nike','Fini','Nestlé','Nespresso','Dolce Gusto','3 Corações','Pilão','Baggio','Laka','Toddy','Nescau','Hellmann','Heinz','Vitarella','Piraquê','Adria','Barilla','Galak','Prestígio','Trento','Sufresh','Del Valle','YoPRO','YoPRO'], key=len, reverse=True)
BRAND_RE = [(b, re.compile(r'\b' + re.escape(b) + r'\b', re.I)) for b in BRANDS]

def clean_name(t):
    t = re.split(r'(?:R\$\s*\d|(?i)(?<![a-z\xe0-\xff])de\s+\d|(?i)(?<![a-z\xe0-\xff])por\s+(?:apenas\s+)?\d|💵|🎟|📌|⭐️|🔗|\bCupom|\bCUPOM|Encaminhe|Loja no Mercado Livre|Anúncio)', t)[0]
    t = re.sub(r'https?://\S+', '', t)
    t = ''.join(c for c in t if c == ' ' or unicodedata.category(c)[0] in 'LN' or c in '.,()%/-+&ªº°\' ')
    t = re.sub(r'\s+', ' ', t).strip(' .,-|')
    return t[:90]

PRICE = r'(\d{1,4}(?:\.\d{3})*,\d{2}|\d{1,4}(?:\.\d{3})*|\d+,\d{2})'
UNIT = r'(?!\s*(?:GB|TB|mb|MB|ml|ML|g\b|kg|KG|L\b|W\b))'
def parse_price(t):
    t = re.sub(r'(?i)(?<=[0-9])(?=por\b)', ' ', t)
    t = re.sub(r'(?<=[a-z\xe0-\xff])(?=De\s+R?\$?\s*\d)', ' ', t)
    m = re.search(r'(?i)(?<![a-z\xe0-\xff])por\s*(?:apenas\s*)?R?\$?\s*' + PRICE + UNIT, t)
    por = m.group(1) if m else ''
    m2 = re.search(r'(?<![a-z\xe0-\xff])[Dd][Ee]\s*R?\$?\s*' + PRICE + UNIT, t)
    de = m2.group(1) if m2 else ''
    if not por:
        m3 = re.search(r'R\$\s*' + PRICE + UNIT, t)
        por = m3.group(1) if m3 else ''
    return de, por

rows_out = []
counts = {}
skipped = 0
for line in open('/tmp/rastreio_dia.tsv', encoding='utf-8'):
    parts = line.rstrip('\n').split('\t')
    if len(parts) < 5: parts += [''] * (5 - len(parts))
    canal, pid, ts, text, link = parts[0], parts[1], parts[2], parts[3], parts[4]
    if EXCL.search(text):
        skipped += 1
        continue
    de, por = parse_price(text)
    name = clean_name(text)
    loja = ''
    for r, n in LOJA_DOM:
        if r.search(link): loja = n; break
    if not loja:
        tl = text.lower()
        if 'mercado livre' in tl or ' no ml' in tl: loja = 'Mercado Livre'
        elif 'amazon' in tl: loja = 'Amazon'
        elif 'shopee' in tl: loja = 'Shopee'
        elif 'magalu' in tl or 'magazine luiza' in tl: loja = 'Magalu'
    cat = 'outros'
    body = (name + ' ' + text) 
    for n, r in CATS:
        if r.search(body): cat = n; break
    marca = ''
    for b, r in BRAND_RE:
        if r.search(name): marca = b; break
    hora = ts[11:16]
    post_link = 'https://t.me/%s/%s' % (canal, pid)
    rows_out.append([cat, name, marca, por, de, loja, canal, hora, post_link])
    counts[cat] = counts.get(cat, 0) + 1

rows_ts = []
for line in open('/tmp/rastreio_dia.tsv', encoding='utf-8'):
    p = line.rstrip('\n').split('\t')
    if len(p) >= 3: rows_ts.append((p[0], p[1], p[2]))
tsmap = {(c, i): t for c, i, t in rows_ts}
rows_out.sort(key=lambda r: tsmap.get((r[6], r[8].rsplit('/',1)[-1]), ''))
with open('/tmp/rastreio_ofertas.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['categoria','produto','marca','preço','de','loja','canal','horário GMT','link do post'])
    w.writerows(rows_out)
print('rows:', len(rows_out), 'excluidos perfume/natura/boticario:', skipped)
for k, v in sorted(counts.items(), key=lambda x: -x[1]): print('%s: %d' % (k, v))
