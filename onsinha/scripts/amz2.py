import re,subprocess,sys
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'
def dp(a):
    h=subprocess.run(['google-chrome','--headless=new','--no-sandbox','--disable-gpu','--user-agent='+UA,'--virtual-time-budget=9000','--dump-dom','https://www.amazon.com.br/dp/'+a],capture_output=True,text=True,timeout=90).stdout
    t=re.search(r'<title>(.*?)</title>',h,re.S)
    p=re.findall(r'"(?:displayPrice|priceAmount)"\s*:\s*"?([^",}]+)',h)
    return len(h),t and t.group(1)[:90],p[:4],'add-to-cart-button' in h
for a in sys.argv[1:]: print(a,dp(a))
