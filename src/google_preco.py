"""Faixa de preco no Google (aba Shopping + resultados com previa de preco), regra dela 07/12:
fonte PRINCIPAL da checagem de preco de comparacao. Selenium simulando humano
(digitacao com atraso aleatorio, rolagem, pausas), sem API paga. Se o Google pedir captcha
ou o Selenium nao existir, devolve None e o revisor segue para as outras fontes."""
import random, re, time, urllib.parse

def _humano(drv, a=0.6, b=1.6):
    time.sleep(random.uniform(a, b))

def _precos_texto(txt):
    out = []
    for m in re.finditer(r"R\$\s?([\d.]+,\d{2})", txt or ""):
        try:
            v = float(m.group(1).replace(".", "").replace(",", "."))
        except ValueError:
            continue
        if 5 <= v <= 200000:
            out.append(v)
    return out

def google_faixa(nome, query=None):
    try:
        from selenium import webdriver
        from selenium.webdriver.common.by import By
        from selenium.webdriver.common.keys import Keys
        from selenium.webdriver.chrome.options import Options
    except Exception:
        return None
    q = query or nome
    op = Options()
    for a in ("--headless=new", "--no-sandbox", "--disable-dev-shm-usage", "--lang=pt-BR",
              "--window-size=1366,900", "--disable-blink-features=AutomationControlled"):
        op.add_argument(a)
    op.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36")
    drv = None
    try:
        drv = webdriver.Chrome(options=op)
        drv.set_page_load_timeout(30)
        drv.get("https://www.google.com/?hl=pt-BR&gl=br")
        _humano(drv, 1.0, 2.0)
        try:
            for b in drv.find_elements(By.XPATH, "//button[.//div[contains(text(),'Aceitar') or contains(text(),'Rejeitar')]]")[:1]:
                b.click(); _humano(drv)
        except Exception:
            pass
        box = drv.find_element(By.NAME, "q")
        for ch in q:
            box.send_keys(ch)
            time.sleep(random.uniform(0.04, 0.17))
        _humano(drv, 0.4, 1.0)
        box.send_keys(Keys.ENTER)
        _humano(drv, 1.5, 2.5)
        if "sorry" in drv.current_url or "captcha" in drv.page_source.lower()[:20000]:
            return None
        precos = []
        precos += _precos_texto(drv.find_element(By.TAG_NAME, "body").text)
        for _ in range(random.randint(2, 3)):
            drv.execute_script("window.scrollBy(0, arguments[0]);", random.randint(500, 900))
            _humano(drv)
        precos += _precos_texto(drv.find_element(By.TAG_NAME, "body").text)
        # aba Shopping
        drv.get("https://www.google.com/search?tbm=shop&hl=pt-BR&gl=br&q=" + urllib.parse.quote(q))
        _humano(drv, 1.5, 2.5)
        if "sorry" not in drv.current_url:
            precos += _precos_texto(drv.find_element(By.TAG_NAME, "body").text)
    except Exception:
        return None
    finally:
        try:
            drv and drv.quit()
        except Exception:
            pass
    precos = sorted(p for p in precos if p > 0)
    if len(precos) < 5:
        return None
    med = precos[len(precos) // 2]
    sane = [p for p in precos if 0.3 * med <= p <= 3 * med]
    if len(sane) < 4:
        return None
    return (sane[len(sane) // 4], sane[(3 * len(sane)) // 4])
