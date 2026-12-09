"""Vitrine categorias: classifica cada link da vitrine (data/vitrine_cat_input.csv)
na taxonomia do SITE da Shopee (nivel 1, as 31 - data/vitrine_cat_tree_site.json),
por productName (decisao da Maite: opcao c; ML/AliExpress/sem nome -> "outros").
productName vem da API oficial de afiliados (productOfferV2), a mesma que o pipeline ja usa.
cat_ids (taxonomia antiga 100xxx) sao preservados do CSV anterior, so como referencia.
Saida: data/vitrine_categorias.csv (link_afiliado,imagem,categoria_nivel1,categoria_nivel2)
e data/vitrine_categorias_lista.txt (id,nome das 31 + Esotericos + outros).
"""
import os, csv, json, time, hashlib, urllib.request, re, unicodedata

app, sec = os.environ["SHOPEE_APP_ID"], os.environ["SHOPEE_SECRET"]
API = "https://open-api.affiliate.shopee.com.br/graphql"


def gql(query):
    p = json.dumps({"query": query}, separators=(",", ":"))
    ts = str(int(time.time()))
    sig = hashlib.sha256((app + ts + p + sec).encode()).hexdigest()
    req = urllib.request.Request(API, p.encode(), {
        "Content-Type": "application/json",
        "Authorization": "SHA256 Credential=%s, Timestamp=%s, Signature=%s" % (app, ts, sig)})
    return json.load(urllib.request.urlopen(req, timeout=25))


if os.environ.get("PROBE") == "1":
    try:
        d = gql("query{listItemFeeds{feeds{feedId feedName}}}")
        feeds = (((d.get("data") or {}).get("listItemFeeds") or {}).get("feeds")) or []
        print("FEEDS:", [(f.get("feedId"), f.get("feedName")) for f in feeds[:20]], flush=True)
    except Exception as e:
        print("listItemFeeds falhou:", str(e)[:200], flush=True)
        feeds = []
    if feeds:
        fid = feeds[0].get("feedId")
        for fields in ("{rows{itemId itemName categoryId categoryName catId catName commissionRate price sales imageUrl}}",
                       "{rows{itemId}}"):
            try:
                d = gql("query{getItemFeedData(feedId:%s,limit:1)%s}" % (fid, fields))
                print("FEEDDATA", fields[:40], "->", json.dumps(d)[:900], flush=True)
                if not d.get("errors"):
                    break
            except Exception as e:
                print("getItemFeedData falhou:", str(e)[:200], flush=True)
    raise SystemExit

# ---------------- classificador por palavras-chave (productName) ----------------

# -*- coding: utf-8 -*-
import re, unicodedata

def norm(s):
    s = unicodedata.normalize("NFKD", s.lower())
    return "".join(c for c in s if not unicodedata.combining(c))

def kws(*words):
    pats = []
    for w in words:
        w = norm(w)
        if " " not in w and not w.endswith("s"):
            pats.append(re.compile(r"\b" + re.escape(w) + r"(s|es)?\b"))
        else:
            pats.append(re.compile(r"\b" + re.escape(w) + r"\b"))
    return pats

RULES = [
    ("Beleza", kws("skincare", "skin care")),
    ("Mãe e Bebê", kws("mae e bebe", "maternidade", "gestante", "fralda", "mamadeira", "chupeta",
        "berco", "carrinho de bebe", "cadeirinha de bebe", "banheira de bebe", "babador", "naninha",
        "bomba de leite", "sling", "andador de bebe", "mordedor", "esterilizador", "roupa de bebe",
        "body bebe", "conjunto bebe", "saidinha maternidade", "trocador de fralda", "enxoval")),
    ("Animais Domésticos", kws("pet", "cachorro", "gato", "racao", "petisco", "coleira", "guia de passeio",
        "comedouro", "bebedouro", "arranhador", "tapete higienico", "areia para gato", "areia de gato",
        "areia para gatos", "casinha de cachorro", "roupa para pet", "roupa pet", "peitoral", "aquario",
        "antipulgas", "shampoo pet", "brinquedo pet", "passaro", "hamster", "gaiola", "sache pet",
        "felino", "canino", "fonte para gatos", "fonte de agua para gatos", "caixa de areia")),
    ("Saúde", kws("suplemento", "luva latex descartavel", "luva descartavel", "calcanhar", "dedos protetores", "protetores de dedo", "vitamina", "colageno", "creatina", "whey", "omega 3", "melatonina",
        "termogenico", "probiotico", "magnesio", "zinco", "coenzima", "biotina", "cloreto de magnesio",
        "termometro", "oximetro", "nebulizador", "inalador", "teste de gravidez", "esparadrapo",
        "curativo", "atadura", "mascara cirurgica", "aparelho de pressao", "glicosimetro",
        "complexo b", "vitamina d", "vitamina c", "ferro quelato", "acido folico", "multivitaminico",
        "fitoterapico", "cha detox", "imunidade", "proteina isolada", "albumina", "bcaa", "glutamina",
        "tala", "joanete", "hallux", "palmilha", "dedeira", "protetor de dedo", "separador de dedo",
        "meias corretivas", "equipo", "fitas ph", "tiras ph", "medidor de ph", "medidor ph", "respirador",
        "massageador", "gota milagrosa", "escova de dente")),
    ("Beleza", kws("maquiagem", "gillette", "wilkinson", "caviar metal", "shimmer", "po corpo", "shavinng", "nails", "de contato colorido", "censes de contato", "lens", "batom", "base facial", "base liquida", "po compacto", "blush", "rimel",
        "delineador", "sombra de olhos", "paleta de sombra", "paleta de sombras", "esmalte", "unha postica",
        "alongamento de unha", "perfume", "hidratante", "serum", "protetor solar", "shampoo", "condicionador",
        "mascara capilar", "cabelo", "chapinha", "secador de cabelo", "babyliss", "modelador de cachos",
        "skincare", "acido hialuronico", "argila", "depilacao", "cera quente", "cilios", "sobrancelha",
        "barba", "pente", "escova de cabelo", "brilho labial", "gloss", "corretivo", "iluminador",
        "contorno facial", "fixador de maquiagem", "esponja de maquiagem", "pincel de maquiagem",
        "lip tint", "mascara facial", "sabonete facial", "tonico facial", "agua micelar", "demaquilante",
        "oleo corporal", "esfoliante", "desodorante", "creme para pentear", "leave in", "tintura de cabelo",
        "progressiva", "botox capilar", "touca de cetim", "megahair", "mega hair", "peruca",
        "aplique", "presilha", "grampo de cabelo", "xuxinha", "scrunchie", "tiara",
        "unha", "manicure", "pedicure", "acrigel", "soft gel", "boleador", "cuticula", "acetona",
        "algodao prensado", "depilador", "lente de contato", "lentes de contato", "massageador facial",
        "lifting facial", "microcorrente", "esqualano", "queratina", "oleo de alecrim", "oleo vegetal",
        "tonico capilar", "antiqueda", "anti-queda", "tratamento capilar", "solucao capilar", "dht",
        "melaleuca", "tea tree", "ojon", "batana", "ricino", "eyelash", "lamina de barbear", "barbear",
        "shaving", "epilador", "removedor de pelos", "lapiseira para olhos", "sombra em bastao",
        "cushion", "lip cream", "prohairin")),
    ("Roupas Plus Size", kws("plus size", "plusize", "tamanho especial")),
    ("Moda Infantil", kws("infantil", "uniforme escolar", "crianca", "kids", "menina", "menino", "teen")),
    ("Sapatos Femininos", kws("salto", "pantufa", "chinelo", "havaianas", "scarpin", "sandalia feminina", "rasteirinha", "sapatilha",
        "bota feminina", "tenis feminino", "chinelo feminino", "mule", "plataforma", "papete feminina",
        "anabela", "oxford feminino")),
    ("Sapatos Masculinos", kws("sapato masculino", "tenis masculino", "chinelo masculino",
        "sandalia masculina", "bota masculina", "mocassim", "sapatenis", "chinelo slide masculino")),
    ("Esotéricos", kws("esoterico", "cruz de porta", "cruz de parede", "wicca", "wiccan", "taro", "tarot", "radiestesia", "radionica",
        "pendulo", "incenso", "incensario", "vela", "pentagrama", "pentaculo", "terco", "amuleto",
        "talisma", "mandala", "hamsa", "olho grego", "olho de horus", "ankh", "buda", "ganesha",
        "deusa", "isis", "hecate", "triskele", "triquetra", "vegvisir", "piramide", "turibulo",
        "defumacao", "palo santo", "pau santo", "sal grosso", "descarrego", "limpeza energetica",
        "agua de florida", "oraculo", "baralho cigano", "runas", "chakra", "chackra", "feng shui",
        "fengshui", "reiki", "selenita", "quartzo", "ametista", "pedra natural", "bola de cristal",
        "ponta de cristal", "cascalho de cristal", "bruxa", "bruxaria", "altar", "pagao", "paganismo",
        "mistico", "kabbalah", "cabala", "arvore da vida", "escalda", "aromaterapia", "sleep balm",
        "diapasao", "pocao magica", "cruz ansata", "guia bruxa", "varinha", "tigela tibetana",
        "harmonizador de ambiente", "7 chakras", "sete ervas", "banho de ervas", "cascais de cristal")),
    ("Roupas Masculinas", kws("camiseta masculina", "camisa masculina", "bermuda masculina",
        "calca masculina", "cueca", "moletom masculino", "conjunto masculino", "regata masculina",
        "jaqueta masculina", "polo masculina", "short masculino", "sunga", "calca cargo masculina",
        "sueter masculino", "casaco masculino", "blusa masculina", "social masculina")),
    ("Roupas Femininas", kws("vestido", "blusa", "camiseta", "moletom", "pulover", "cardigan", "meias femininas", "meia feminina", "calca xadrez", "look praia", "camisa transparente", "blusa feminina", "cropped", "saia", "short feminino",
        "calca feminina", "conjunto feminino", "body feminino", "lingerie", "sutia", "calcinha",
        "camisola", "pijama feminino", "pijamas de flanela", "legging", "biquini", "maio",
        "moletom feminino", "cardiga", "blazer feminino", "macacao feminino", "camiseta feminina",
        "regata feminina", "moda praia", "saida de praia", "top fitness", "calca flare", "calca wide",
        "calca cargo feminina", "corset", "corsario", "tubinho", "camisa feminina", "sueter feminino",
        "jaqueta feminina", "casaco feminino", "espartilho", "meia arrastao", "kigurumi", "short praia feminino",
        "calca jogger", "hot pants", "camiseta basica", "camiseta t-shirt feminina", "t-shirt feminina")),
    ("Bolsas Masculinas", kws("mochila masculina", "carteira masculina", "pasta masculina",
        "shoulder bag masculina", "bolsa masculina")),
    ("Bolsas Femininas", kws("bolsa feminina", "mochila feminina", "pochete", "necessaire",
        "carteira feminina", "tote bag", "clutch", "bag feminina", "mochila", "bolsa", "frasqueira",
        "maleta de maquiagem", "maleta carrinho")),
    ("Brinquedos e Hobbies", kws("brinquedo", "molde bipartido", "moldes kit", "tira de couro", "couro ecologico", "bobina espuma", "perola", "entremeio", "singer", "maquina costura", "craft", "laca", "clipes de jacare", "grampos de crocodilo", "clipes de crocodilo", "maquina de costura portatil", "boneca", "boneco", "pelucia", "lego", "blocos de montar",
        "quebra cabeca", "jogo de tabuleiro", "slime", "massinha", "carrinho de brinquedo",
        "carrinho de controle remoto", "action figure", "funko", "colecionavel", "croche", "trico",
        "bordado", "pintura por numeros", "diamond painting", "scrapbook", "violao", "guitarra",
        "teclado musical", "ukulele", "flauta", "cavaquinho", "instrumento musical", "bebe reborn",
        "casa de boneca", "pista de carrinho", "nerf", "bazuca de agua", "piscina de bolinha",
        "artesanato", "tecido", "guipir", "tricoline", "tergal", "feltro", "micanga", "strass",
        "tule", "tinta acrilica", "tinta ceramica", "engobe", "esteca", "tela para pintura",
        "telas para pintura", "selo de cera", "cera de selo", "carimbo", "washi tape",
        "maquina de costura", "tesoura de costura", "tesoura costura", "patchwork", "resina epoxi",
        "biscuit", "plumas e penas", "flores secas", "jogo de xadrez", "pecas de xadrez",
        "spike com furo", "argola elo", "corrente banhada", "estilete de precisao", "base de corte",
        "base corte", "solvente", "papel fotografico", "cera de abelha", "cera de soja", "cera de coco",
        "essencia para velas", "essencia para sabonetes", "pavio", "cartela de strass", "adesivos para artesanato",
        "mini tesoura", "espatulas inox para pintura", "facas de pintura", "kit estecas", "tinta guache",
        "fantasia", "cosplay", "halloween", "asa de anjo", "asas de anjo", "asas pretas")),
    ("Esportes e Lazer", kws("academia", "bussola", "musculacao", "yoga", "pilates", "fitness", "halter", "anilha",
        "barra fixa", "elastico de resistencia", "corda de pular", "colchonete", "bicicleta", "bike",
        "patins", "skate", "bola de futebol", "futebol", "volei", "basquete", "chuteira", "meiao",
        "camisa de time", "camping", "barraca", "pesca", "vara de pescar", "natacao", "boia",
        "squeeze", "luva de academia", "joelheira", "munhequeira", "cinta de levantamento", "kimono jiu",
        "raquete", "tenis de mesa", "ping pong", "trilha", "mochila de trilha", "lanterna de cabeca",
        "isolante termico", "saco de dormir", "rede de descanso", "kayak", "caiaque", "stand up",
        "garrafa de agua esportiva", "garrafa esportiva", "gym")),
    ("Computadores e Acessórios", kws("notebook", "mouse", "teclado", "monitor", "gabinete",
        "placa de video", "ssd", "hd externo", "pendrive", "pen drive", "memoria ram", "processador",
        "placa mae", "webcam", "mousepad", "hub usb", "suporte para notebook", "impressora",
        "roteador", "cabo hdmi", "computador", "all in one", "chromebook", "macbook",
        "case gaveta externa", "gaveta externa", "dvd-rw")),
    ("Jogos e Consoles", kws("console", "playstation", "ps4", "ps5", "xbox", "nintendo", "videogame",
        "joystick", "controle de videogame", "jogo de videogame", "cadeira gamer", "mesa gamer",
        "headset gamer", "mouse gamer", "teclado gamer", "gamer", "minecraft", "roblox", "steam deck")),
    ("Celulares e Dispositivos", kws("celular", "microscopio", "fonte ajustavel", "conector p4", "smartphone", "iphone", "capinha", "capa de celular",
        "pelicula", "carregador", "cabo usb", "cabo tipo c", "powerbank", "power bank",
        "suporte de celular", "ring light", "tripe de celular", "smartwatch", "smart band", "smartband",
        "tablet", "capa de tablet", "kindle", "caixinha de som", "fone de celular", "galaxy", "xiaomi",
        "redmi", "poco phone", "motorola", "realme", "pulseira de smartwatch", "controle remoto bluetooth",
        "projetor", "microscopio digital", "suporte para telefone", "suporte para selfie")),
    ("Áudio", kws("fone de ouvido", "fone bluetooth", "headphone", "headset", "caixa de som", "soundbar",
        "microfone", "alto falante", "tws", "earbuds", "speaker", "fone sem fio", "airpods")),
    ("Câmeras e Drones", kws("camera fotografica", "camera digital", "drone", "gopro", "lente de camera",
        "filmadora", "instax", "polaroid", "tripe fotografico", "camera de seguranca", "camera ip",
        "camera de acao", "camera de filme", "camera instantanea", "camera analogica", "suporte fundo infinito",
        "fundo fotografico", "estudio fotografico", "tripé bola", "ballhead", "filtro gelatina")),
    ("Eletrodomésticos", kws("airfryer", "air fryer", "fritadeira eletrica", "liquidificador", "batedeira",
        "micro ondas", "microondas", "geladeira", "fogao", "forno eletrico", "cafeteira", "sanduicheira",
        "grill", "torradeira", "mixer", "processador de alimentos", "espremedor", "purificador de agua",
        "ventilador", "climatizador", "ar condicionado", "aquecedor", "umidificador", "aspirador de po",
        "robo aspirador", "ferro de passar", "maquina de lavar", "lava loucas", "secadora de roupas",
        "coifa", "cooktop", "adega", "freezer", "maquina de cafe", "wafleira", "crepeira",
        "panela eletrica", "chuveiro eletrico", "torneira eletrica", "lavadora", "multiprocessador",
        "seladora a vacuo", "seladora a vacuo domestica")),
    ("Alimentos e Bebidas", kws("alimento", "comida", "snack", "chocolate", "biscoito", "cafe em graos",
        "capsula de cafe", "cha ", "tempero", "molho", "azeite", "granola", "doces", "bala de",
        "geleia", "mel ", "bebida", "energetico", "refrigerante", "suco", "vinho", "cerveja",
        "kit festa", "leite condensado", "farofa", "pipoca", "castanha", "amendoim", "barra de cereais",
        "cereal", "cafe", "nescafe", "erva mate", "chimarrao", "tic tac", "pastilha", "salgadinho",
        "casquinha de sorvete", "recheio", "sorvete")),
    ("Livros e Revistas", kws("livro", "livros", "box livros", "romance", "quadrinhos", "revista",
        "box de livros", "livro infantil", "literatura", "hq ")),
    ("Papelaria", kws("caderno", "lupa", "medir ph", "quadrinho decorativo", "caneta", "lapis", "borracha escolar", "estojo", "marca texto",
        "post it", "post-it", "adesivo", "planner", "agenda", "fichario", "clips", "grampeador",
        "tesoura escolar", "regua", "calculadora", "kit escolar", "material escolar", "diario",
        "sketchbook", "canetinha", "giz de cera", "tinta guache", "aquarela", "pincel", "apontador",
        "corretivo escolar", "lousa magica", "papel sulfite", "papel avena", "papel polen", "papel a3",
        "bloco jornal", "bloco de desenho", "marcador brush", "sign pen", "canetas zebra", "sarasa",
        "canetas muji", "guilhotina", "album de fotos", "album em glitter", "pasta canaleta",
        "massa adesiva", "mangas a5", "photocard", "cartela de adesivos", "cartelas de adesivos")),
    ("Relógios", kws("relogio de pulso", "relogio masculino", "relogio feminino", "relogio")),
    ("Acessórios de Moda", kws("colar", "aneis", "isqueiro", "caps", "brinco", "pulseira", "anel", "tornozeleira", "berloque",
        "choker", "gargantilha", "bijuteria", "semijoia", "semi joia", "cinto", "carteira",
        "oculos de sol", "lenco", "echarpe", "cachecol", "luva de inverno", "bone", "chapeu", "gorro",
        "bucket hat", "piercing", "broche", "presilha de cabelo", "tiara", "porta joia", "joia",
        "pingente", "alargador", "peso de orelha", "pesos de orelha", "luvas longas", "luva de renda",
        "luvas de renda", "luva longa", "mascara de renda", "bracelete", "corrente de cabeca",
        "laco de perna", "fa gotica", "fa gotico", "circlet", "diadema", "camafeu", "ear clip")),
    ("Automóveis", kws("carro", "envelopamento", "insulfim", "ppf", "automovel", "para choque", "capa de banco", "tapete de carro",
        "som automotivo", "multimidia automotiva", "camera de re", "ambientador de carro",
        "aspirador de carro", "organizador de carro", "suporte veicular", "calota", "pneu")),
    ("Motocicletas", kws("moto", "motocicleta", "capacete", "luva de moto", "jaqueta de motoqueiro",
        "bau de moto", "bauleto")),
    ("Viagens e Bagagens", kws("mala de viagem", "mala de bordo", "organizador de mala",
        "etiqueta de mala", "travesseiro de pescoco", "mochila de viagem", "bagagem")),
    ("Casa e Construção", kws("jardim", "assadeira", "balde", "organizadora", "sacos reutilizaveis", "mangueira", "vidros modulados", "carrinho compras", "escova de bambu", "dimy", "rosa do deserto", "petalas de rosa", "lixa d'agua", "lixa dagua", "planta", "vaso", "substrato", "semente", "adubo", "ferramenta",
        "furadeira", "parafusadeira", "chave de fenda", "torneira", "chuveiro", "luminaria", "abajur",
        "cortina", "tapete", "almofada", "lencol", "cobertor", "edredom", "travesseiro", "toalha",
        "organizador", "caixa organizadora", "cabide", "prateleira", "nicho", "espelho", "quadro",
        "enfeite", "decoracao", "cozinha", "panela", "frigideira", "talher", "copo", "caneca",
        "garrafa termica", "marmita", "pote", "forma de bolo", "utensilio", "faca", "tabua de corte",
        "escorredor", "lixeira", "vassoura", "rodo", "pano de chao", "mop", "colcha", "mesa",
        "cadeira", "guarda roupa", "rack", "painel de tv", "movel", "fita led", "tomada", "extensao",
        "filtro de linha", "churrasqueira", "rede eletrica", "porta retrato", "vaso decorativo",
        "cama", "sofa", "poltrona", "escada", "toldo", "varal", "cesto", "fruteira", "jogo americano",
        "americano", "suporte de parede", "gancho", "adesivo de parede", "papel de parede", "rodape",
        "fechadura", "macaneta", "dobradica", "parafuso", "broca", "serra", "martelo", "alicate",
        "trena", "nivel", "epi", "armazenamento", "colmeia", "sapateira", "arara para roupas",
        "penteadeira", "escrivaninha", "estante", "banheira", "ofuro", "tela mosquiteira", "mosquiteira",
        "forma de gelo", "cubos de gelo", "bandeja de gelo", "molde de gelo", "gelo", "licoreira",
        "garrafa de vidro", "chaleira", "bule", "xicara", "tigela", "saladeira", "bowl", "boleira",
        "porta copos", "tabua", "pilao", "almofariz", "manteigueira", "mantegueira", "saboneteira",
        "porta mantimento", "puxa saco", "porta algodao", "ampulheta", "castical", "candelabro",
        "bandeja decorativa", "bandeja espelhada", "poster", "moldura", "arvore de natal", "natal",
        "pisca pisca", "ponteira natalina", "lampada", "escova de limpeza", "panos de limpeza",
        "pano de limpeza", "esponja", "limpa pisos", "limpeza", "pulverizador", "borrifador",
        "seladora", "coletor de pelos", "saco para lavar roupas", "carrinho de compras",
        "carrinho de feira", "puff", "coberta", "manta", "vidro modulado", "vidro para balcao",
        "duto flexivel", "cabo rabicho", "dimmer", "cultivo", "grow", "irrigacao", "gotejamento",
        "rega automatica", "turfa", "estufa", "fertirrigacao", "scrog", "budclip", "boveda",
        "led plant", "luzes para plantas", "dolomita", "colher de areia", "sino", "kit plantio",
        "vasos de 20 litros", "aromatizador", "difusor de ambiente", "essencia aromatizante",
        "essencia lavanda", "tela mosquiteira", "porta vela", "porta-vela", "rede elastica",
        "kit casa limpa", "escovinha", "valvula pump", "rolha", "jogo de porta copos", "hash")),
    ("Shopee Doações", kws("doacao", "caridade")),
]

def classifica(nome):
    if not nome:
        return "outros"
    n = " " + norm(nome).replace("~"," ").replace("_"," ") + " "
    for cat, pats in RULES:
        for p in pats:
            if p.search(n):
                return cat
    return "outros"


# ---------------- execucao ----------------
if __name__ == "__main__":

    tree_site = json.load(open("data/vitrine_cat_tree_site.json", encoding="utf-8"))
    l1 = {cid: v["nome"] for cid, v in tree_site.items() if not v.get("parent") or v["parent"] == "0"}

    rows = list(csv.DictReader(open("data/vitrine_cat_input.csv", encoding="utf-8")))
    print("links:", len(rows), flush=True)

    out = open("data/vitrine_categorias.csv", "w", encoding="utf-8", newline="")
    w = csv.writer(out)
    w.writerow(["link_afiliado", "imagem", "categoria_nivel1", "categoria_nivel2"])

    ok = fail = 0
    contagem = {}
    for i, r in enumerate(rows):
        shop, item, link = r["shop_id"], r["item_id"], r["link_afiliado"]
        nome = None
        imagem = ""
        q = 'query{productOfferV2(itemId:%s,shopId:%s){nodes{productName imageUrl}}}' % (item, shop)
        for t in range(3):
            try:
                d = gql(q)
                nodes = (((d.get("data") or {}).get("productOfferV2") or {}).get("nodes")) or []
                if nodes:
                    nome = nodes[0].get("productName") or ""
                    imagem = nodes[0].get("imageUrl") or ""
                elif not d.get("errors"):
                    nome = ""
                if nome is not None:
                    break
            except Exception as e:
                print("retry", i, str(e)[:80], flush=True)
                time.sleep(3)
        if nome is None:
            fail += 1
            cat = "outros"
            nome = ""
            imagem = ""
        else:
            ok += 1
            cat = classifica(nome)
        contagem[cat] = contagem.get(cat, 0) + 1
        w.writerow([link, imagem, cat, ""])
        if i % 50 == 0:
            print("progresso", i, "ok", ok, "fail", fail, flush=True)
        time.sleep(1)

    out.close()

    with open("data/vitrine_categorias_lista.txt", "w", encoding="utf-8") as f:
        f.write("cat_id_site,categoria_nivel1\n")
        for cid, nome in sorted(l1.items(), key=lambda x: x[1]):
            f.write("%s,%s\n" % (cid, nome))
        f.write(",Esotéricos\n")
        f.write(",outros\n")

    print("fim. ok", ok, "fail", fail, flush=True)
    print("contagem:", json.dumps(contagem, ensure_ascii=False, sort_keys=True), flush=True)
