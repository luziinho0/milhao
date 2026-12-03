// Cotações ao vivo para a tela inicial do Milhão: criptomoedas, dólar e euro em reais.
// Roda na Cloudflare (Pages Functions), sem chave nenhuma, e fica 2 minutos em cache.
// Cripto: Mercado Bitcoin (corretora brasileira, em reais), com a CoinGecko de reserva.
// Moedas: AwesomeAPI, com a PTAX do Banco Central de reserva (oficial, atualizada algumas vezes por dia).

const CRIPTO = [["bitcoin", "BTC", "Bitcoin"], ["ethereum", "ETH", "Ethereum"], ["solana", "SOL", "Solana"], ["ripple", "XRP", "XRP"]];
const COINGECKO = "https://api.coingecko.com/api/v3/simple/price?ids=" + CRIPTO.map((c) => c[0]).join(",") +
  "&vs_currencies=brl&include_24hr_change=true&include_last_updated_at=true";
const MERCADO_BITCOIN = "https://api.mercadobitcoin.net/api/v4/tickers?symbols=" + CRIPTO.map((c) => c[1] + "-BRL").join(",");
const MOEDAS = "https://economia.awesomeapi.com.br/json/last/USD-BRL,EUR-BRL";
const PTAX = (moeda, de, ate) => "https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/CotacaoMoedaPeriodo(moeda=@moeda,dataInicial=@dataInicial,dataFinalCotacao=@dataFinalCotacao)" +
  `?@moeda='${moeda}'&@dataInicial='${de}'&@dataFinalCotacao='${ate}'&$format=json&$select=cotacaoVenda,dataHoraCotacao,tipoBoletim`;
const CACHE_S = 120, ESPERA_MS = 5000;

const num = (v) => { const n = typeof v === "number" ? v : parseFloat(v); return Number.isFinite(n) ? n : null; };
const quandoISO = (s) => (Number.isFinite(s) && s > 1e9 ? new Date(s * 1000).toISOString() : null);

async function json(url) {
  const ctl = new AbortController(), timer = setTimeout(() => ctl.abort(), ESPERA_MS);
  try {
    const r = await fetch(url, { signal: ctl.signal, cf: { cacheTtl: 60, cacheEverything: true },
      headers: { "user-agent": "MilhaoMercado/1.0 (+https://usemilhao.com.br)", accept: "application/json" } });
    if (!r.ok) throw new Error("HTTP " + r.status);
    return await r.json();
  } finally { clearTimeout(timer); }
}

function lerCoinGecko(d) {
  return CRIPTO.map(([id, sigla, nome]) => {
    const x = d?.[id], preco = num(x?.brl), v = num(x?.brl_24h_change);
    return preco && preco > 0 ? { id: sigla, nome, tipo: "cripto", preco, var: v == null ? null : v / 100, janela: "24h",
      quando: quandoISO(x.last_updated_at), fonte: "CoinGecko" } : null;
  }).filter(Boolean);
}
function lerMercadoBitcoin(d) {
  const por = Object.fromEntries((Array.isArray(d) ? d : []).map((t) => [String(t.pair || "").split("-")[0], t]));
  return CRIPTO.map(([, sigla, nome]) => {
    const t = por[sigla], ult = num(t?.last), ab = num(t?.open);
    return ult && ult > 0 ? { id: sigla, nome, tipo: "cripto", preco: ult, var: ab ? ult / ab - 1 : null, janela: "24h",
      quando: quandoISO(num(t.date)), fonte: "Mercado Bitcoin" } : null;
  }).filter(Boolean);
}
function lerMoedas(d) {
  return [["USDBRL", "USD", "Dólar"], ["EURBRL", "EUR", "Euro"]].map(([k, sigla, nome]) => {
    const x = d?.[k], preco = num(x?.bid), v = num(x?.pctChange);
    return preco && preco > 0 ? { id: sigla, nome, tipo: "moeda", preco, var: v == null ? null : v / 100, janela: "dia",
      quando: quandoISO(num(x.timestamp)), fonte: "AwesomeAPI" } : null;
  }).filter(Boolean);
}
// PTAX: último boletim do dia contra o fechamento do dia útil anterior
function lerPtax(d, sigla, nome) {
  const v = (d?.value || []).filter((x) => num(x.cotacaoVenda) > 0 && /^\d{4}-\d\d-\d\d \d\d:\d\d/.test(x.dataHoraCotacao || ""));
  const ult = v.at(-1); if (!ult) return null;
  const dia = ult.dataHoraCotacao.slice(0, 10);
  const antes = [...v].reverse().find((x) => x.dataHoraCotacao.slice(0, 10) < dia && x.tipoBoletim === "Fechamento");
  const preco = num(ult.cotacaoVenda), base = num(antes?.cotacaoVenda);
  return { id: sigla, nome, tipo: "moeda", preco, var: base ? preco / base - 1 : null, janela: "dia",
    quando: new Date(ult.dataHoraCotacao.slice(0, 19).replace(" ", "T") + "-03:00").toISOString(), fonte: "Banco Central (PTAX)" };
}
const mmddaaaa = (t) => { const d = new Date(t); return `${String(d.getUTCMonth() + 1).padStart(2, "0")}-${String(d.getUTCDate()).padStart(2, "0")}-${d.getUTCFullYear()}`; };

async function montar() {
  const falhas = [];   // só o nome da fonte e o motivo (ex.: HTTP 429), para saber quando alguma cai
  const motivo = (e) => String(e?.name === "AbortError" ? "tempo esgotado" : e?.message || e).slice(0, 60);
  const [mb, moedas] = await Promise.allSettled([json(MERCADO_BITCOIN), json(MOEDAS)]);
  let cripto = mb.status === "fulfilled" ? lerMercadoBitcoin(mb.value) : [];
  if (mb.status === "rejected") falhas.push({ fonte: "Mercado Bitcoin", motivo: motivo(mb.reason) });
  if (cripto.length < 2) {
    try { cripto = lerCoinGecko(await json(COINGECKO)); } catch (e) { falhas.push({ fonte: "CoinGecko", motivo: motivo(e) }); }
  }
  let fx = moedas.status === "fulfilled" ? lerMoedas(moedas.value) : [];
  if (moedas.status === "rejected") falhas.push({ fonte: "AwesomeAPI", motivo: motivo(moedas.reason) });
  if (fx.length < 2) {   // reserva oficial: PTAX do Banco Central
    const de = mmddaaaa(Date.now() - 10 * 864e5), ate = mmddaaaa(Date.now() + 864e5);
    const pt = await Promise.allSettled([json(PTAX("USD", de, ate)), json(PTAX("EUR", de, ate))]);
    const lidos = [[pt[0], "USD", "Dólar"], [pt[1], "EUR", "Euro"]].map(([r, s, n]) => {
      if (r.status === "rejected") { falhas.push({ fonte: "PTAX " + s, motivo: motivo(r.reason) }); return null; }
      return lerPtax(r.value, s, n);
    }).filter(Boolean);
    if (lidos.length) fx = lidos;
  }
  // sanidade: descarta variação absurda (erro da fonte), nunca o preço inteiro
  const itens = [...fx, ...cripto].map((i) => (i.var != null && Math.abs(i.var) > 0.9 ? { ...i, var: null } : i));
  return { atualizado: new Date().toISOString(), itens, falhas };
}

export async function onRequestGet({ request, waitUntil }) {
  const temCache = typeof caches !== "undefined";
  const chave = new Request(new URL("/api/mercado?v=1", request.url).toString());
  if (temCache) { const r = await caches.default.match(chave); if (r) return r; }
  let corpo, status = 200;
  try { corpo = await montar(); } catch { corpo = { atualizado: new Date().toISOString(), itens: [] }; }
  if (!corpo.itens.length) status = 503;
  const resp = new Response(JSON.stringify(corpo), { status, headers: {
    "content-type": "application/json; charset=utf-8", "cache-control": `public, max-age=${status === 200 ? 60 : 15}`,
    "x-content-type-options": "nosniff" } });
  if (temCache && status === 200) {
    const guardar = new Response(resp.clone().body, resp);
    guardar.headers.set("cache-control", `public, max-age=${CACHE_S}`);
    waitUntil(caches.default.put(chave, guardar));
  }
  return resp;
}
