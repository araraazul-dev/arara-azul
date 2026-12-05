from shopee_q import q
import json,time
allr=[];pg=1
while pg<=80:
    r=q('{productOfferV2(shopId:398944029,limit:10,page:%d){nodes{itemId productName price priceMin priceMax priceDiscountRate sales ratingStar offerLink productLink}pageInfo{hasNextPage}}}'%pg)
    if 'errors' in r:
        if '10030' in str(r) : time.sleep(3);continue
        print('err',pg,r['errors'][0]['message']);break
    d=r['data']['productOfferV2'];allr+=d['nodes']
    if not d['pageInfo']['hasNextPage']:break
    pg+=1;time.sleep(0.8)
json.dump(allr,open('/downloads/state/comparativos/popularpet_shopee.json','w'),ensure_ascii=False)
print(len(allr),pg)
