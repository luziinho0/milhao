// Cotações ao vivo para a tela inicial do Milhão: criptomoedas, dólar e euro em reais.
// Roda na Cloudflare (Pages Functions), sem chave nenhuma, e fica 2 minutos em cache.
// Cripto: CoinGecko, com o Mercado Bitcoin de reserva. Moedas: AwesomeAPI.

const CRIPTO = [["bitcoin", "BTC", "Bitcoin"], ["ethereum", "ETH", "Ethereum"], ["solana", "SOL", "Solana"], ["ripple", "XRP", "XRP"]];
const COINGECKO = "https://api.coingecko.com/api/v3/simple/price?ids=" + CRIPTO.map((c) => c[0]).join(",") +
  "&vs_currencies=brl&include_24hr_change=true&include_last_updated_at=true";
const MERCADO_BITCOIN = "https://api.mercadobitcoin.net/api/v4/tickers?symbols=" + CRIPTO.map((c) => c[1] + "-BRL").join(",");
const MOEDAS = "https://economia.awesomeapi.com.br/json/last/USD-BRL,EUR-BRL";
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

async function montar() {
  const [cg, moedas] = await Promise.allSettled([json(COINGECKO), json(MOEDAS)]);
  let cripto = cg.status === "fulfilled" ? lerCoinGecko(cg.value) : [];
  if (cripto.length < 2) {
    try { cripto = lerMercadoBitcoin(await json(MERCADO_BITCOIN)); } catch { /* fica sem cripto */ }
  }
  const fx = moedas.status === "fulfilled" ? lerMoedas(moedas.value) : [];
  // sanidade: descarta variação absurda (erro da fonte), nunca o preço inteiro
  const itens = [...fx, ...cripto].map((i) => (i.var != null && Math.abs(i.var) > 0.9 ? { ...i, var: null } : i));
  return { atualizado: new Date().toISOString(), itens };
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
