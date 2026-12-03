// Manchetes de economia, mercado e cripto para a tela inicial do Milhão.
// Roda na Cloudflare (Pages Functions): lê os feeds RSS que as próprias fontes publicam,
// guarda título, link, fonte, horário, a imagem e um resumo curto que a própria fonte publica no feed
// (nunca o texto da matéria) e devolve em JSON.
// Fica 10 minutos em cache, então as fontes recebem poucas visitas nossas.

const FONTES = [
  { id: "infomoney", nome: "InfoMoney", site: "https://www.infomoney.com.br", url: "https://www.infomoney.com.br/feed/", dominio: "infomoney.com.br", imagens: ["www.infomoney.com.br"], tema: "Mercado",
    // o feed do InfoMoney mistura tudo: ficamos só com as seções de dinheiro
    caminhos: { "/mercados/": "Mercado", "/onde-investir/": "Mercado", "/economia/": "Economia", "/minhas-financas/": "Economia",
      "/negocios/": "Mercado", "/business/": "Mercado", "/cripto/": "Cripto" } },
  { id: "moneytimes", nome: "Money Times", site: "https://www.moneytimes.com.br", url: "https://www.moneytimes.com.br/feed/", dominio: "moneytimes.com.br", imagens: ["www.moneytimes.com.br"], tema: "Mercado" },
  { id: "agenciabrasil", nome: "Agência Brasil", site: "https://agenciabrasil.ebc.com.br/economia", url: "https://agenciabrasil.ebc.com.br/rss/economia/feed.xml", dominio: "agenciabrasil.ebc.com.br", imagens: ["imagens.ebc.com.br"], tema: "Economia" },
  { id: "portaldobitcoin", nome: "Portal do Bitcoin", site: "https://portaldobitcoin.uol.com.br", url: "https://portaldobitcoin.uol.com.br/feed/", dominio: "portaldobitcoin.uol.com.br", imagens: ["portaldobitcoin.uol.com.br"], tema: "Cripto" },
];
const POR_FONTE = 15, MAXIMO = 45, CACHE_S = 600, ESPERA_MS = 6000;

const ENTIDADES = { amp: "&", lt: "<", gt: ">", quot: '"', apos: "'", nbsp: " ", hellip: "…", ndash: "–", mdash: "—",
  lsquo: "‘", rsquo: "’", ldquo: "“", rdquo: "”", laquo: "«", raquo: "»" };
function limpar(s) {
  return String(s || "")
    .replace(/<!\[CDATA\[([\s\S]*?)\]\]>/g, "$1")
    .replace(/<[^>]*>/g, " ")
    .replace(/&#x([0-9a-f]+);/gi, (_, h) => cp(parseInt(h, 16)))
    .replace(/&#(\d+);/g, (_, d) => cp(parseInt(d, 10)))
    .replace(/&([a-z]+);/gi, (m, n) => ENTIDADES[n.toLowerCase()] ?? m)
    .replace(/<\/?[a-z][^>]*>/gi, " ")   // tags que vieram escapadas (&lt;p&gt;)
    .replace(/[\u0000-\u001f\u007f\u200b-\u200f\u202a-\u202e\u2066-\u2069]/g, " ")
    .replace(/\s+/g, " ").trim();
}
const cp = (n) => (n > 0 && n < 0x110000 && !(n >= 0xd800 && n < 0xe000) ? String.fromCodePoint(n) : " ");
const tag = (bloco, nome) => { const m = bloco.match(new RegExp(`<${nome}(?:\\s[^>]*)?>([\\s\\S]*?)</${nome}>`, "i")); return m ? m[1] : ""; };

// só aceita link https do próprio site da fonte
function linkSeguro(bruto, dominio) {
  try {
    const u = new URL(limpar(bruto));
    if (u.protocol !== "https:" || u.username || u.password) return null;
    if (u.hostname !== dominio && !u.hostname.endsWith("." + dominio)) return null;
    for (const p of [...u.searchParams.keys()]) if (/^utm_|^fbclid$|^gclid$/i.test(p)) u.searchParams.delete(p);
    return u.toString();
  } catch { return null; }
}

// imagem: só https e só do servidor de imagens da própria fonte
function imagemSegura(bruto, hosts) {
  try {
    const u = new URL(limpar(bruto));
    if (u.protocol !== "https:" || u.username || u.password || !hosts.includes(u.hostname)) return null;
    if (!/\.(jpe?g|png|webp|gif)$/i.test(u.pathname) && u.hostname !== "imagens.ebc.com.br") return null;
    return u.toString();
  } catch { return null; }
}
function acharImagem(b, fonte) {
  const cands = [];
  for (const m of b.matchAll(/<media:(?:content|thumbnail)\b[^>]*\burl="([^"]+)"[^>]*>/gi)) cands.push(m[1]);
  for (const m of b.matchAll(/<enclosure\b[^>]*\burl="([^"]+)"[^>]*type="image\/[^"]*"[^>]*>/gi)) cands.push(m[1]);
  const destaque = tag(b, "imagem-destaque"); if (destaque) cands.push((limpar(destaque).match(/https:\/\/\S+/) || [""])[0]);
  const html = limpar(tag(b, "description").replace(/<!\[CDATA\[|\]\]>/g, "")) + " " + tag(b, "description") + " " + tag(b, "content:encoded");
  const img = html.replace(/&amp;/g, "&").match(/<img\b[^>]*\bsrc=["']([^"']+)["']/i); if (img) cands.push(img[1]);
  for (const c of cands) { const ok = imagemSegura(c, fonte.imagens || []); if (ok) return ok; }
  return null;
}
// resumo: o começo da descrição que a fonte publica no feed, cortado em ~260 caracteres
function acharResumo(b, titulo) {
  let r = limpar(tag(b, "description")).replace(/\s*(The post|O post)\b.*?(appeared first on|apareceu primeiro em)\b.*$/i, "").trim();
  if (!r || r.toLowerCase() === titulo.toLowerCase()) return null;
  if (r.length > 260) r = r.slice(0, 260).replace(/\s+\S*$/, "") + "…";
  return r;
}

function lerFeed(xml, fonte) {
  const itens = [];
  for (const m of String(xml).matchAll(/<item[\s>][\s\S]*?<\/item>/gi)) {
    const b = m[0];
    const titulo = limpar(tag(b, "title")).slice(0, 220);
    const link = linkSeguro(tag(b, "link") || tag(b, "guid"), fonte.dominio);
    const quando = Date.parse(limpar(tag(b, "pubDate")) || limpar(tag(b, "dc:date")));
    if (!titulo || !link || !Number.isFinite(quando)) continue;
    let tema = fonte.tema;
    if (fonte.caminhos) {
      const caminho = new URL(link).pathname;
      const achou = Object.entries(fonte.caminhos).find(([p]) => caminho.startsWith(p));
      if (!achou) continue;
      tema = achou[1];
    }
    const n = { t: titulo, u: link, f: fonte.nome, d: new Date(quando).toISOString(), c: tema };
    const img = acharImagem(b, fonte), r = acharResumo(b, titulo);
    if (img) n.i = img;
    if (r) n.r = r;
    itens.push(n);
    if (itens.length >= POR_FONTE) break;
  }
  return itens;
}

async function baixar(fonte) {
  const ctl = new AbortController(), timer = setTimeout(() => ctl.abort(), ESPERA_MS);
  try {
    const r = await fetch(fonte.url, { signal: ctl.signal, cf: { cacheTtl: 300, cacheEverything: true },
      headers: { "user-agent": "MilhaoNoticias/1.0 (+https://usemilhao.com.br)", accept: "application/rss+xml, application/xml, text/xml" } });
    if (!r.ok) throw new Error("HTTP " + r.status);
    const texto = await r.text();
    return lerFeed(texto.slice(0, 2_000_000), fonte);
  } finally { clearTimeout(timer); }
}

async function montar() {
  const res = await Promise.allSettled(FONTES.map(baixar));
  const agora = Date.now(), vistos = new Set(), itens = [];
  const fontes = FONTES.map((f, i) => ({ nome: f.nome, site: f.site, ok: res[i].status === "fulfilled" && res[i].value.length > 0 }));
  for (const r of res) if (r.status === "fulfilled") for (const n of r.value) {
    const chave = n.t.toLowerCase().normalize("NFD").replace(/[^a-z0-9]/g, "").slice(0, 80);
    if (vistos.has(chave) || Date.parse(n.d) > agora + 36e5 || agora - Date.parse(n.d) > 4 * 864e5) continue;
    vistos.add(chave); itens.push(n);
  }
  itens.sort((a, b) => b.d.localeCompare(a.d));
  return { atualizado: new Date(agora).toISOString(), fontes, itens: itens.slice(0, MAXIMO) };
}

export async function onRequestGet({ request, waitUntil }) {
  const temCache = typeof caches !== "undefined";
  const chave = new Request(new URL("/api/noticias?v=2", request.url).toString());
  if (temCache) { const r = await caches.default.match(chave); if (r) return r; }
  let corpo, status = 200;
  try { corpo = await montar(); } catch { corpo = { atualizado: new Date().toISOString(), fontes: [], itens: [] }; status = 503; }
  const resp = new Response(JSON.stringify(corpo), { status, headers: {
    "content-type": "application/json; charset=utf-8", "cache-control": `public, max-age=${status === 200 ? 300 : 30}`,
    "x-content-type-options": "nosniff" } });
  if (temCache && status === 200 && corpo.itens.length) {
    const guardar = new Response(resp.clone().body, resp);
    guardar.headers.set("cache-control", `public, max-age=${CACHE_S}`);
    waitUntil(caches.default.put(chave, guardar));
  }
  return resp;
}
