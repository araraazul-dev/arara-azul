"""Vitrine categorias: classifica cada link da vitrine (data/vitrine_cat_input.csv)
na taxonomia do SITE da Shopee (nivel 1, as 31 - data/vitrine_cat_tree_site.json),
por productName (decisao da Maite: opcao c; ML/AliExpress/sem nome -> "outros").
productName vem da API oficial de afiliados (productOfferV2), a mesma que o pipeline ja usa.
cat_ids (taxonomia antiga 100xxx) sao preservados do CSV anterior, so como referencia.
Saida: data/vitrine_categorias.csv (link_afiliado,categoria_nivel1,categoria_nivel2,cat_ids,nome_produto)
e data/vitrine_categorias_lista.txt (id,nome das 31 + outros).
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

def norm(s):
    s = unicodedata.normalize("NFKD", s.lower())
    return "".join(c for c in s if not unicodedata.combining(c))

def kws(*words):
    return [re.compile(r"\b" + re.escape(norm(w)) + r"\b") for w in words]

RULES = [
    ("Beleza", kws("skincare", "skin care")),  # guarda: rotina de pele nao e suplemento
    ("Mãe e Bebê", kws("mae e bebe", "maternidade", "gestante", "fralda", "mamadeira", "chupeta",
        "berco", "carrinho de bebe", "cadeirinha de bebe", "banheira de bebe", "babador", "naninha",
        "bomba de leite", "sling", "andador de bebe", "mordedor", "esterilizador", "roupa de bebe",
        "body bebe", "conjunto bebe", "saidinha maternidade", "trocador de fralda", "enxoval")),
    ("Animais Domésticos", kws("pet", "cachorro", "gato", "racao", "petisco", "coleira", "guia de passeio",
        "comedouro", "bebedouro", "arranhador", "tapete higienico", "areia para gato", "areia de gato",
        "casinha de cachorro", "roupa para pet", "roupa pet", "peitoral", "aquario", "antipulgas",
        "shampoo pet", "brinquedo pet", "passaro", "hamster", "gaiola", "sache pet", "felino", "canino")),
    ("Saúde", kws("suplemento", "vitamina", "colageno", "creatina", "whey", "omega 3", "melatonina",
        "termogenico", "probiotico", "magnesio", "zinco", "coenzima", "biotina", "cloreto de magnesio",
        "termometro", "oximetro", "nebulizador", "inalador", "teste de gravidez", "esparadrapo",
        "curativo", "atadura", "mascara cirurgica", "aparelho de pressao", "glicosimetro",
        "complexo b", "vitamina d", "vitamina c", "ferro quelato", "acido folico", "multivitaminico",
        "fitoterapico", "cha detox", "imunidade", "proteina isolada", "albumina", "bcaa", "glutamina")),
    ("Beleza", kws("maquiagem", "batom", "base facial", "base liquida", "po compacto", "blush", "rimel",
        "delineador", "sombra de olhos", "paleta de sombra", "esmalte", "unha postica", "alongamento de unha",
        "perfume", "hidratante", "serum", "protetor solar", "shampoo", "condicionador", "mascara capilar",
        "cabelo", "chapinha", "secador de cabelo", "babyliss", "modelador de cachos", "skincare",
        "acido hialuronico", "argila", "depilacao", "cera quente", "cilios", "sobrancelha", "barba",
        "pente", "escova de cabelo", "tocador", "brilho labial", "gloss", "corretivo", "iluminador",
        "contorno facial", "prima", "fixador de maquiagem", "esponja de maquiagem", "pincel de maquiagem",
        "lip tint", "mascara facial", "sabonete facial", "tonico facial", "agua micelar", "demaquilante",
        "oleo corporal", "esfoliante", "desodorante", "creme para pentear", "leave in", "tintura de cabelo",
        "progressiva", "botox capilar", "touca de cetim", "franja", "megahair", "mega hair", "peruca",
        "aplique", "presilha", "grampo de cabelo", "rabo de cavalo", "xuxinha", "scrunchie", "tiara")),
    ("Roupas Plus Size", kws("plus size", "plusize", "tamanho especial")),
    ("Moda Infantil", kws("infantil", "crianca", "kids", "menina", "menino", "teen")),
    ("Sapatos Femininos", kws("salto", "scarpin", "sandalia feminina", "rasteirinha", "sapatilha",
        "bota feminina", "tenis feminino", "chinelo feminino", "mule", "plataforma", "papete feminina",
        "anabela", "oxford feminino")),
    ("Sapatos Masculinos", kws("sapato masculino", "tenis masculino", "chinelo masculino",
        "sandalia masculina", "bota masculina", "mocassim", "sapatenis", "chinelo slide masculino")),
    ("Roupas Femininas", kws("vestido", "blusa feminina", "cropped", "saia", "short feminino",
        "calca feminina", "conjunto feminino", "body feminino", "lingerie", "sutia", "calcinha",
        "camisola", "pijama feminino", "legging", "biquini", "maio", "moletom feminino", "cardiga",
        "blazer feminino", "macacao feminino", "camiseta feminina", "regata feminina", "moda praia",
        "saida de praia", "top fitness", "calca flare", "calca wide", "calca cargo feminina", "corset",
        "corsario", "tubinho", "camisa feminina", "sueter feminino", "jaqueta feminina", "casaco feminino")),
    ("Roupas Masculinas", kws("camiseta masculina", "camisa masculina", "bermuda masculina",
        "calca masculina", "cueca", "moletom masculino", "conjunto masculino", "regata masculina",
        "jaqueta masculina", "polo masculina", "short masculino", "sunga", "calca cargo masculina",
        "sueter masculino", "casaco masculino", "blusa masculina", "social masculina")),
    ("Bolsas Masculinas", kws("mochila masculina", "carteira masculina", "pasta masculina",
        "shoulder bag masculina", "bolsa masculina")),
    ("Bolsas Femininas", kws("bolsa feminina", "mochila feminina", "pochete", "necessaire",
        "carteira feminina", "tote bag", "clutch", "bag feminina", "mochila", "bolsa", "frasqueira")),
    ("Brinquedos e Hobbies", kws("brinquedo", "boneca", "boneco", "pelucia", "lego", "blocos de montar",
        "quebra cabeca", "jogo de tabuleiro", "slime", "massinha", "carrinho de brinquedo",
        "carrinho de controle remoto", "action figure", "funko", "colecionavel", "croche", "trico",
        "bordado", "pintura por numeros", "diamond painting", "scrapbook", "violao", "guitarra",
        "teclado musical", "ukulele", "flauta", "cavaquinho", "instrumento musical", "bebe reborn",
        "casa de boneca", "pista de carrinho", "nerf", "bazuca de agua", "piscina de bolinha")),
    ("Esportes e Lazer", kws("academia", "musculacao", "yoga", "pilates", "fitness", "halter", "anilha",
        "barra fixa", "elastico de resistencia", "corda de pular", "colchonete", "bicicleta", "bike",
        "patins", "skate", "bola de futebol", "futebol", "volei", "basquete", "chuteira", "meiao",
        "camisa de time", "camping", "barraca", "pesca", "vara de pescar", "natacao", "boia",
        "squeeze", "luva de academia", "joelheira", "munhequeira", "cinta de levantamento", "kimono jiu",
        "raquete", "tenis de mesa", "ping pong", "trilha", "mochila de trilha", "lanterna de cabeca",
        "isolante termico", "saco de dormir", "rede de descanso", "kayak", "caiaque", "stand up")),
    ("Computadores e Acessórios", kws("notebook", "mouse", "teclado", "monitor", "gabinete",
        "placa de video", "ssd", "hd externo", "pendrive", "pen drive", "memoria ram", "processador",
        "placa mae", "webcam", "mousepad", "hub usb", "suporte para notebook", "impressora",
        "roteador", "cabo hdmi", "computador", "all in one", "chromebook", "macbook")),
    ("Jogos e Consoles", kws("console", "playstation", "ps4", "ps5", "xbox", "nintendo", "videogame",
        "joystick", "controle de videogame", "jogo de videogame", "cadeira gamer", "mesa gamer",
        "headset gamer", "mouse gamer", "teclado gamer", "gamer", "minecraft", "roblox", "steam deck")),
    ("Celulares e Dispositivos", kws("celular", "smartphone", "iphone", "capinha", "capa de celular",
        "pelicula", "carregador", "cabo usb", "cabo tipo c", "powerbank", "power bank",
        "suporte de celular", "ring light", "tripe de celular", "smartwatch", "smart band", "smartband",
        "tablet", "capa de tablet", "kindle", "caixinha de som", "fone de celular", "galaxy", "xiaomi",
        "redmi", "poco phone", "motorola", "realme", "pulseira de smartwatch")),
    ("Áudio", kws("fone de ouvido", "fone bluetooth", "headphone", "headset", "caixa de som", "soundbar",
        "microfone", "alto falante", "tws", "earbuds", "speaker", "fone sem fio", "airpods")),
    ("Câmeras e Drones", kws("camera fotografica", "camera digital", "drone", "gopro", "lente de camera",
        "filmadora", "instax", "polaroid", "tripe fotografico", "camera de seguranca", "camera ip",
        "camera de acao")),
    ("Eletrodomésticos", kws("airfryer", "air fryer", "fritadeira eletrica", "liquidificador", "batedeira",
        "micro ondas", "microondas", "geladeira", "fogao", "forno eletrico", "cafeteira", "sanduicheira",
        "grill", "torradeira", "mixer", "processador de alimentos", "espremedor", "purificador de agua",
        "ventilador", "climatizador", "ar condicionado", "aquecedor", "umidificador", "aspirador de po",
        "robo aspirador", "ferro de passar", "maquina de lavar", "lava loucas", "secadora de roupas",
        "coifa", "cooktop", "adega", "freezer", "maquina de cafe", "wafleira", "crepeira",
        "panela eletrica", "chuveiro eletrico", "torneira eletrica", "lavadora", "multiprocessador")),
    ("Alimentos e Bebidas", kws("alimento", "comida", "snack", "chocolate", "biscoito", "cafe em graos",
        "capsula de cafe", "cha ", "tempero", "molho", "azeite", "granola", "doces", "bala de",
        "geleia", "mel ", "bebida", "energetico", "refrigerante", "suco", "vinho", "cerveja",
        "kit festa", "aniversario kit", "leite condensado", "farofa", "pipoca", "castanha",
        "amendoim", "barra de cereais", "cereal")),
    ("Livros e Revistas", kws("livro", "livros", "box livros", "romance", "manga", "quadrinhos", "revista", "box de livros",
        "livro infantil", "literatura")),
    ("Papelaria", kws("caderno", "caneta", "lapis", "borracha escolar", "estojo", "marca texto",
        "post it", "adesivo", "planner", "agenda", "fichario", "clips", "grampeador", "tesoura escolar",
        "regua", "calculadora", "kit escolar", "material escolar", "diario", "sketchbook", "canetinha",
        "giz de cera", "tinta guache", "aquarela", "pincel", "apontador", "corretivo escolar",
        "lousa magica", "papel sulfite")),
    ("Relógios", kws("relogio de pulso", "relogio masculino", "relogio feminino", "relogio")),
    ("Acessórios de Moda", kws("colar", "brinco", "pulseira", "anel", "tornozeleira", "berloque",
        "choker", "gargantilha", "bijuteria", "semijoia", "semi joia", "cinto", "carteira",
        "oculos de sol", "lenco", "echarpe", "cachecol", "luva de inverno", "bone", "chapeu", "gorro",
        "bucket hat", "piercing", "broche", "presilha de cabelo", "tiara", "porta joia", "joia")),
    ("Automóveis", kws("carro", "automovel", "para choque", "capa de banco", "tapete de carro",
        "som automotivo", "multimidia automotiva", "camera de re", "ambientador de carro",
        "aspirador de carro", "organizador de carro", "suporte veicular", "calota", "pneu")),
    ("Motocicletas", kws("moto", "motocicleta", "capacete", "luva de moto", "jaqueta de motoqueiro",
        "bau de moto", "bauleto")),
    ("Viagens e Bagagens", kws("mala de viagem", "mala de bordo", "organizador de mala",
        "etiqueta de mala", "travesseiro de pescoco", "mochila de viagem", "bagagem")),
    ("Casa e Construção", kws("jardim", "planta", "vaso", "substrato", "semente", "adubo", "ferramenta",
        "furadeira", "parafusadeira", "chave de fenda", "torneira", "chuveiro", "luminaria", "abajur",
        "cortina", "tapete", "almofada", "lencol", "cobertor", "edredom", "travesseiro", "toalha",
        "organizador", "caixa organizadora", "cabide", "prateleira", "nicho", "espelho", "quadro",
        "enfeite", "decoracao", "cozinha", "panela", "frigideira", "talher", "copo", "caneca",
        "garrafa termica", "marmita", "pote", "forma de bolo", "utensilio", "faca", "tabua de corte",
        "escorredor", "lixeira", "vassoura", "rodo", "pano de chao", "mop", "colcha", "mesa",
        "cadeira", "guarda roupa", "rack", "painel de tv", "movel", "fita led", "tomada", "extensao",
        "filtro de linha", "churrasqueira", "rede eletrica", "porta retrato", "vaso decorativo",
        "cama", "sofa", "poltrona", "escada", "toldo", "varal", "cesto", "fruteira", "jogo americano",
        "descanco de panela", "americano", "suporte de parede", "gancho", "adesivo de parede",
        "papel de parede", "rodape", "fechadura", "macaneta", "dobradica", "parafuso", "broca",
        "serra", "martelo", "alicate", "trena", "nivel", "capacete de obra", "epi")),
    ("Shopee Doações", kws("doacao", "caridade")),
]

def classifica(nome):
    if not nome:
        return "outros"
    n = " " + norm(nome) + " "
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

    # preserva cat_ids do CSV anterior (taxonomia 100xxx, so referencia)
    catids_ant = {}
    try:
        for r in csv.DictReader(open("data/vitrine_categorias.csv", encoding="utf-8")):
            catids_ant[r["link_afiliado"]] = r.get("cat_ids", "")
    except FileNotFoundError:
        pass

    out = open("data/vitrine_categorias.csv", "w", encoding="utf-8", newline="")
    w = csv.writer(out)
    w.writerow(["link_afiliado", "categoria_nivel1", "categoria_nivel2", "cat_ids", "nome_produto"])

    ok = fail = 0
    contagem = {}
    for i, r in enumerate(rows):
        shop, item, link = r["shop_id"], r["item_id"], r["link_afiliado"]
        nome = None
        q = 'query{productOfferV2(itemId:%s,shopId:%s){nodes{productName}}}' % (item, shop)
        for t in range(3):
            try:
                d = gql(q)
                nodes = (((d.get("data") or {}).get("productOfferV2") or {}).get("nodes")) or []
                if nodes:
                    nome = nodes[0].get("productName") or ""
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
        else:
            ok += 1
            cat = classifica(nome)
        contagem[cat] = contagem.get(cat, 0) + 1
        w.writerow([link, cat, "", catids_ant.get(link, ""), nome])
        if i % 50 == 0:
            print("progresso", i, "ok", ok, "fail", fail, flush=True)
        time.sleep(1)

    out.close()

    with open("data/vitrine_categorias_lista.txt", "w", encoding="utf-8") as f:
        f.write("cat_id_site,categoria_nivel1\n")
        for cid, nome in sorted(l1.items(), key=lambda x: x[1]):
            f.write("%s,%s\n" % (cid, nome))
        f.write(",outros\n")

    print("fim. ok", ok, "fail", fail, flush=True)
    print("contagem:", json.dumps(contagem, ensure_ascii=False, sort_keys=True), flush=True)
