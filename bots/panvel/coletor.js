// BOT PANVEL - coletor da tabela diaria de precos cheios.
//
// Roda DENTRO do navegador de verdade (cloud browser), na origem
// panvel.com. Fora de um navegador real a Akamai devolve 403 para
// qualquer IP de datacenter (testado: curl, python, runner do GitHub
// Actions). Por isso o bot nao roda em GitHub Actions: a execucao
// diaria e dirigida pela Instinct, que executa este script com
// `cloud_browser execute-js --background` numa aba aberta em
// https://www.panvel.com/ e monta a tabela com monta_tabela.py.
//
// Metodo (descoberto 06/12/2026 inspecionando o front Angular/BFF):
//   POST https://www.panvel.com/api/v3/search?type=CSR&uf=RS
//   headers obrigatorios: Content-Type, Accept, user-id, client-ip,
//     sessionId, search-new (sem eles a API devolve 400)
//   body: {term:"", itemsPerPage:100, currentPage:N,
//          assortment:"mais relevantes", searchOffers:false,
//          searchType:"term", filters:[
//            {name:"sellers", values:["Panvel"]},        // so vendido e
//                                                         // entregue pela
//                                                         // propria Panvel
//            {name:"descricao_da_categoria_2", values:[grupo]}]}
// A busca sem termo e limitada a 10.000 resultados, entao varremos
// grupo a grupo (facet descricao_da_categoria_2) e deduplicamos por
// panvelCode.
//
// Regra dela (06/12): REMEDIOS ficam fora da tabela. O criterio e o
// campo event.itemCategory1 de cada item: exclui "Medicamentos" (e
// "Panvel Clinic", vacinas e aplicacoes, que sao servicos). O filtro
// e aplicado no monta_tabela.py; aqui so guardamos a categoria.
//
// Preco cheio = price.originalPrice (o "de"); quando nao existe, cai
// para price.dealPrice. Nunca usamos preco promocional.
//
// Uso: defina GRUPOS (lista de slugs da facet) ou deixe null para o
// script buscar a lista de grupos sozinho na primeira chamada.

const GRUPOS_FIXOS = null; // ou ["cabelo","banho",...] pra rodar em lotes

const H = {"Content-Type":"application/json","Accept":"application/json",
  "user-id":"8601417","client-ip":"1",
  "sessionId":String(Date.now()).slice(0,10),"search-new":"A"};

async function busca(body){
  const r = await fetch("/api/v3/search?type=CSR&uf=RS",
    {method:"POST", headers:H, body:JSON.stringify(body)});
  if(!r.ok) throw new Error("HTTP "+r.status);
  return r.json();
}

async function listaGrupos(){
  const d = await busca({term:"",itemsPerPage:1,currentPage:1,
    assortment:"mais relevantes",searchOffers:false,searchType:"term",
    filters:[{name:"sellers",values:["Panvel"]}]});
  const f = (d.filters||[]).find(x=>x.name==="descricao_da_categoria_2");
  const g = {};
  for (const v of (f&&f.filters||[])) g[v.filterValue]=1;
  return Object.keys(g);
}

const grupos = GRUPOS_FIXOS || await listaGrupos();
const out = [];
const erros = [];
for (const g of grupos){
  let p = 1, totalPages = 1;
  try{
    do{
      const d = await busca({term:"",itemsPerPage:100,currentPage:p,
        assortment:"mais relevantes",searchOffers:false,searchType:"term",
        filters:[{name:"sellers",values:["Panvel"]},
                 {name:"descricao_da_categoria_2",values:[g]}]});
      totalPages = d.totalPages||1;
      for (const i of (d.items||[])){
        const pr = i.price||{};
        out.push({c:i.panvelCode, n:i.name, b:i.brandName||"",
                  p:pr.originalPrice||pr.dealPrice||0, l:i.link||"",
                  e:(i.event&&i.event.itemCategory1)||""});
      }
      p++;
      await new Promise(r=>setTimeout(r,250)); // educado com a loja
    } while (p<=totalPages && p<=100);
  }catch(e){ erros.push(g+": "+String(e)); }
}
return JSON.stringify({n:out.length, erros, itens:out});
