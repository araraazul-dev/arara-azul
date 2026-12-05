(() => {
  const t = document.body.innerText;
  const sellerM = t.match(/(?:Vendido e entregue por|Vendido por|Por)\s+([A-ZÀ-Úa-z0-9 .&_-]{2,40})/);
  const ratingM = t.match(/(\d\.\d)\s*(?:de 5|\||\n)/);
  const revM = t.match(/(\+?\d[\d.,]*\s*(?:mil\s*)?(?:avalia|coment|opini|vendidos)[^\n]{0,30})/i);
  const prices = [...t.matchAll(/R\$\s?[\d.,]+/g)].map(m=>m[0]).slice(0,8);
  let link = location.href.split('?')[0];
  const canon = document.querySelector('link[rel=canonical]');
  if (canon) link = canon.href.split('?')[0];
  return JSON.stringify({seller: sellerM?sellerM[1]:null, rating: ratingM?ratingM[1]:null, reviews: revM?revM[1]:null, prices, link});
})()
