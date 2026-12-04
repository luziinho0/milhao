"""Gerador dos posts do Instagram do Milhão (1080 x 1350), na identidade da marca.

Uso:  python3 posts.py roteiro.json pasta-de-saida
Gera um PNG por post, legendas.txt e um PDF com as artes e as legendas.
O roteiro.json segue o formato de exemplo.json (veja LEIA-ME.md).
"""
import base64, html, json, sys, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
import fundos as FU

AQUI = Path(__file__).resolve().parent
CHROME = "/usr/bin/google-chrome"

FLORESTA, MATA, MATA2, VIVO = "#0A3527", "#0B6E4F", "#0F8A62", "#2FCB8F"
NEVOA, TINTA, TINTA2, SUAVE, OURO, QUEDA = "#F4F7F5", "#13241C", "#4A5D53", "#B8D3C6", "#D9A642", "#B93A26"

FONTE_GOOGLE = "/tmp/google-fonts/ofl/archivo/Archivo[wdth,wght].ttf"

def baixar_fonte():
    """Busca a Archivo (licença OFL) no repositório público google/fonts, só a pasta dela."""
    import subprocess
    if Path(FONTE_GOOGLE).exists(): return
    subprocess.run(["git", "clone", "-q", "--depth", "1", "--filter=blob:none", "--sparse",
                    "https://github.com/google/fonts", "/tmp/google-fonts"], check=True)
    subprocess.run(["git", "-C", "/tmp/google-fonts", "sparse-checkout", "set", "ofl/archivo"], check=True)

def css():
    local = AQUI / "fonte-archivo.b64"
    if local.exists():
        src = f'url(data:font/woff2;base64,{local.read_text().strip()}) format("woff2")'
    else:
        baixar_fonte(); src = f'url("file://{FONTE_GOOGLE}") format("truetype")'
    return f'''@font-face{{font-family:Archivo;src:{src};font-weight:100 900;font-stretch:62% 125%}}
*{{box-sizing:border-box}} html,body{{margin:0;padding:0}}
body{{font-family:Archivo,sans-serif;font-variant-numeric:tabular-nums}}
.peca{{position:relative;overflow:hidden;width:1080px;height:1350px}}
.post{{position:absolute;inset:0;padding:96px 84px 0}}
.post>*:not(.fundo-ilu){{position:relative;z-index:1}}
.post>.data,.post>.fontes,.post>.tela-print,.post>.ilustra,.post>.assina{{position:absolute}}
.escuro{{background:radial-gradient(circle at 85% 8%,#155A41 0,{FLORESTA} 58%);color:#F2F8F5}}
.claro{{background:{NEVOA};color:{TINTA}}}
.eyebrow{{font-weight:650;font-size:32px;color:{VIVO};margin:0 0 26px}}
.claro .eyebrow{{color:{MATA}}}
.titulo{{font-weight:800;font-stretch:112%;font-size:76px;line-height:1.04;letter-spacing:-1.5px;margin:0}}
.titulo.menor{{font-size:66px}}
.lead{{font-size:33px;line-height:1.4;color:{SUAVE};margin:24px 0 0;max-width:900px}}
.claro .lead{{color:{TINTA2}}}
.data{{right:84px;top:98px;margin:0;font-weight:600;font-size:28px;line-height:1.2;color:{SUAVE}}}
.claro .data{{color:{TINTA2}}}
.logo{{display:inline-flex;align-items:center;line-height:1;white-space:nowrap;font-size:34px}}
.logo b{{font-weight:850;font-stretch:125%;letter-spacing:-.025em}} .logo i{{font-style:normal;color:{VIVO}}}
.claro .logo b{{color:{MATA}}} .claro .logo i{{color:{MATA2}}}
.assina{{left:84px;right:84px;bottom:64px;display:flex;align-items:center;justify-content:space-between}}
.assina span{{font-size:26px;font-weight:600;color:{SUAVE}}} .claro .assina span{{color:{TINTA2}}}
.grade4{{display:grid;grid-template-columns:1fr 1fr;gap:22px;margin-top:56px}}
.bloco{{background:rgba(255,255,255,.06);border:2px solid rgba(255,255,255,.12);border-radius:28px;padding:34px 36px 32px}}
.bloco span{{display:block;font-size:28px;font-weight:600;color:{SUAVE}}}
.bloco strong{{display:block;white-space:nowrap;font-weight:850;font-stretch:112%;font-size:62px;letter-spacing:-1.5px;margin:10px 0 6px;line-height:1}}
.bloco em{{display:block;font-style:normal;font-size:30px;font-weight:700}}
.bloco p{{margin:10px 0 0;font-size:25px;line-height:1.35;color:#9FBFB0}}
.sobe{{color:{VIVO}}} .cai{{color:#FF8D78}} .claro .cai{{color:{QUEDA}}} .claro .sobe{{color:{MATA}}} .neutro{{}}
.fontes{{left:84px;right:84px;bottom:150px;font-size:22px;line-height:1.4;color:#8FB1A2;margin:0}}
.claro .fontes{{color:{TINTA2}}}
.grande{{font-weight:850;font-stretch:125%;font-size:250px;line-height:.9;letter-spacing:-8px;margin:30px 0 0;white-space:nowrap}}
.grande.medio{{font-size:190px;letter-spacing:-6px}}
.sub-grande{{font-weight:700;font-stretch:112%;font-size:54px;margin:16px 0 0;letter-spacing:-1px}}
.texto{{font-size:36px;line-height:1.42;color:{SUAVE};margin:44px 0 0;max-width:900px}}
.texto b{{color:#F2F8F5}} .claro .texto{{color:{TINTA2}}} .claro .texto b{{color:{TINTA}}}
.itens{{list-style:none;padding:0;margin:48px 0 0;display:flex;flex-direction:column;gap:22px}}
.itens li{{background:rgba(255,255,255,.06);border:2px solid rgba(255,255,255,.12);border-radius:24px;padding:28px 34px;font-size:32px;line-height:1.38;color:{SUAVE}}}
.itens li b{{display:block;color:#F2F8F5;font-size:35px;margin-bottom:6px}}
.claro .itens li{{background:#fff;border-color:#DCE4DF;color:{TINTA2}}} .claro .itens li b{{color:{MATA}}}
.passos{{display:flex;flex-direction:column;gap:22px;margin-top:52px}}
.cartao{{position:relative;background:#FFFFFF;border:2px solid #DCE4DF;border-radius:26px;padding:36px 40px 36px 120px}}
.cartao i{{position:absolute;left:36px;top:36px;width:60px;height:60px;border-radius:50%;background:{MATA};color:#fff;font-style:normal;font-weight:800;font-size:32px;display:flex;align-items:center;justify-content:center}}
.cartao b{{display:block;font-weight:750;font-size:36px;color:{MATA};margin-bottom:12px}}
.cartao p{{margin:0;font-size:33px;line-height:1.42;color:{TINTA2}}}
.escuro .cartao{{background:rgba(255,255,255,.06);border-color:rgba(255,255,255,.12)}} .escuro .cartao b{{color:#F2F8F5}} .escuro .cartao p{{color:{SUAVE}}}
.tela-print{{left:84px;right:84px;top:560px;border-radius:24px;overflow:hidden;border:2px solid rgba(255,255,255,.14);background:#F4F7F5}}
.tela-print img{{display:block;width:100%}}
.ilustra{{left:84px;bottom:150px;font-size:22px;color:#8FB1A2;margin:0}}
'''

def e(s):
    """Escapa texto, mas deixa <b> e </b> (negrito) passarem."""
    return html.escape(str(s or "")).replace("&lt;b&gt;", "<b>").replace("&lt;/b&gt;", "</b>")

def corpo(p):
    t = p["modelo"]
    if t == "resumo":
        bl = "".join(f'<div class="bloco"><span>{e(b["rotulo"])}</span><strong class="{b.get("tom","neutro")}">{e(b["valor"])}</strong>'
                     + (f'<em class="{b.get("detalhe_tom","neutro")}">{e(b["detalhe"])}</em>' if b.get("detalhe_tom") else f'<p>{e(b.get("detalhe",""))}</p>')
                     + '</div>' for b in p["blocos"])
        return f'<h1 class="titulo">{e(p["titulo"])}</h1><div class="grade4">{bl}</div>'
    if t == "numero":
        cls = "grande medio" if len(p["numero"]) > 5 else "grande"
        return (f'<p class="{cls} {p.get("tom","neutro")}">{e(p["numero"])}</p><p class="sub-grande">{e(p["subtitulo"])}</p>'
                f'<p class="texto">{e(p["texto"])}</p>')
    if t == "lista":
        it = "".join(f'<li><b>{e(i["t"])}</b>{e(i["d"])}</li>' for i in p["itens"])
        return f'<h1 class="titulo">{e(p["titulo"])}</h1><p class="lead">{e(p.get("lead"))}</p><ul class="itens">{it}</ul>'
    if t == "passos":
        ps = "".join(f'<div class="cartao"><i>{k}</i><b>{e(i["t"])}</b><p>{e(i["d"])}</p></div>' for k, i in enumerate(p["passos"], 1))
        return f'<h1 class="titulo">{e(p["titulo"])}</h1><div class="passos">{ps}</div>'
    if t == "manchete":
        return f'<h1 class="titulo">{e(p["titulo"])}</h1><p class="lead">{e(p.get("lead"))}</p><p class="texto">{e(p["texto"])}</p>'
    if t == "app":
        img = Path(p["imagem"]); img = img if img.is_absolute() else AQUI / img
        b64 = base64.b64encode(img.read_bytes()).decode()
        return (f'<h1 class="titulo">{e(p["titulo"])}</h1><p class="lead">{e(p.get("lead"))}</p>'
                f'<div class="tela-print"><img src="data:image/png;base64,{b64}"></div><p class="ilustra">{e(p.get("nota"))}</p>')
    raise ValueError(f"modelo desconhecido: {t}")

def post_html(p):
    tema = p.get("tema", "claro" if p["modelo"] == "passos" else "escuro")
    fundo = FU.FUNDOS[p.get("fundo", "velas")]()
    titulo = p.get("titulo", "")
    if len(titulo) > 46: p = {**p}; corpo_html = corpo(p).replace('class="titulo"', 'class="titulo menor"', 1)
    else: corpo_html = corpo(p)
    data = f'<p class="data">{e(p["data"])}</p>' if p.get("data") else ""
    fontes = f'<p class="fontes">{e(p["fontes"])}</p>' if p.get("fontes") else ""
    return (f'<div class="peca"><div class="post {tema}">{fundo}<p class="eyebrow">{e(p["eyebrow"])}</p>{data}{corpo_html}{fontes}'
            f'<div class="assina"><span class="logo"><b>Milhão<i>.</i></b></span><span>usemilhao.com.br</span></div></div></div>')

def main(roteiro, saida):
    r = json.loads(Path(roteiro).read_text(encoding="utf-8"))
    saida = Path(saida); saida.mkdir(parents=True, exist_ok=True)
    estilo = css(); feitos = []
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        pg = br.new_page(viewport={"width": 1080, "height": 1350})
        tmp = Path(tempfile.mkdtemp())
        for k, p in enumerate(r["posts"], 1):
            arq = saida / f'Milhão {r["dia"]} {k}-{p["nome"]}.png'
            (tmp / "p.html").write_text(f'<!DOCTYPE html><meta charset="utf-8"><style>{estilo}</style>{post_html(p)}', encoding="utf-8")
            pg.goto(f"file://{tmp/'p.html'}"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(250)
            pg.query_selector(".peca").screenshot(path=str(arq)); feitos.append((arq, p))
        # legendas e PDF
        (saida / "legendas.txt").write_text("\n\n".join(f'== Post {k}: {p["nome"]} ==\n{p["legenda"]}' for k, (a, p) in enumerate(feitos, 1)), encoding="utf-8")
        pags = "".join(f'<section><img src="data:image/png;base64,{base64.b64encode(a.read_bytes()).decode()}"><div class="txt"><p class="n">Post {k} de {len(feitos)}'
                       + (f' · sugestão: {e(p["horario"])}' if p.get("horario") else "") + f'</p><h2>Legenda</h2><pre>{html.escape(p["legenda"])}</pre></div></section>'
                       for k, (a, p) in enumerate(feitos, 1))
        capa = f'<section class="capa"><h1>{e(r.get("capa_titulo", "Posts do dia"))}</h1><p>{e(r.get("capa_texto", ""))}</p></section>'
        doc = (f'<!DOCTYPE html><meta charset="utf-8"><style>{estilo.split("*{")[0]}@page{{size:297mm 210mm;margin:0}}body{{margin:0;font-family:Archivo,sans-serif;color:{FLORESTA}}}'
               f'section{{page-break-after:always;height:210mm;display:flex;gap:12mm;padding:12mm 14mm;box-sizing:border-box;align-items:center}}'
               f'img{{height:186mm;border-radius:4mm}}.txt{{flex:1}}.n{{color:{MATA};font-weight:700;margin:0 0 2mm}}h2{{margin:0 0 4mm;font-size:22pt}}'
               f'pre{{white-space:pre-wrap;font:11.5pt/1.5 Archivo,sans-serif;margin:0}}.capa{{background:{FLORESTA};color:#fff;flex-direction:column;justify-content:center;align-items:flex-start;padding:0 24mm}}'
               f'.capa h1{{font-size:40pt;margin:0 0 6mm}}.capa p{{font-size:14pt;color:{SUAVE};max-width:200mm;line-height:1.5;margin:0}}</style>{capa}{pags}')
        (tmp / "pdf.html").write_text(doc, encoding="utf-8")
        pg.goto(f"file://{tmp/'pdf.html'}"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(400)
        nome_pdf = r.get("pdf", f'Milhão - posts {r["dia"]}.pdf')
        pg.pdf(path=str(saida / nome_pdf), width="297mm", height="210mm", print_background=True)
        br.close()
    print("\n".join(str(a) for a, _ in feitos)); print(saida / nome_pdf)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
