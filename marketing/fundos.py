"""Fundos ilustrados (SVG) para os posts do Milhão, nas cores da marca."""
import math, random
VIVO, OURO, QUEDA, MATA = "#2FCB8F", "#D9A642", "#FF8D78", "#0B6E4F"

def _svg(corpo, defs="", estilo=""):
    return (f'<svg class="fundo-ilu" style="position:absolute;inset:0;z-index:0;pointer-events:none;{estilo}" '
            f'viewBox="0 0 1080 1350" width="1080" height="1350"><defs>{defs}</defs>{corpo}</svg>')

def serie(n, ini, semente, tend, queda_final=0):
    r = random.Random(semente); v = ini; out = []
    for i in range(n):
        v += r.uniform(-1, 1) * 9 + tend
        if i > n * 0.8: v -= queda_final
        out.append(v)
    return out

def linha(vals, x0, x1, ybase, escala):
    pts = [(x0 + (x1 - x0) * i / (len(vals) - 1), ybase - v * escala) for i, v in enumerate(vals)]
    return pts, " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)

def grafico_queda(cor=QUEDA, semente=3, topo=900, base=1170, op=.42, subir=False):
    """Grafico de linha que sobe e cai no fim, com area em degrade, ocupando a faixa de baixo."""
    vals = serie(60, 0, semente, 0.6 if subir else 1.6, queda_final=-7 if subir else 9)
    mn, mx = min(vals), max(vals)
    vals = [(v - mn) / (mx - mn) for v in vals]
    pts, s = linha(vals, -10, 1090, base - 40, base - 40 - topo)
    area = f"-10,{base+120} " + s + f" 1090,{base+120}"
    xf, yf = pts[-1]
    grade = "".join(f'<line x1="0" x2="1080" y1="{y}" y2="{y}" stroke="#fff" stroke-opacity=".05" stroke-dasharray="4 10"/>' for y in range(topo, base, 90))
    defs = (f'<linearGradient id="ga{semente}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{cor}" stop-opacity=".30"/>'
            f'<stop offset="1" stop-color="{cor}" stop-opacity="0"/></linearGradient>'
            f'<linearGradient id="gl{semente}" x1="0" x2="1"><stop offset="0" stop-color="{VIVO}"/><stop offset=".72" stop-color="{VIVO}"/><stop offset=".86" stop-color="{cor}"/></linearGradient>')
    corpo = (f'<g opacity="{op}">{grade}<polygon points="{area}" fill="url(#ga{semente})"/>'
             f'<polyline points="{s}" fill="none" stroke="url(#gl{semente})" stroke-width="5" stroke-linejoin="round"/>'
             f'<circle cx="{xf-14:.0f}" cy="{yf:.0f}" r="12" fill="{cor}"/><circle cx="{xf-14:.0f}" cy="{yf:.0f}" r="30" fill="{cor}" opacity=".25"/></g>')
    return _svg(corpo, defs)

def guilhoche(cx, cy, R, r, d, voltas, cor, op, larg=1.4, passos=2400):
    pts = []
    for i in range(passos + 1):
        t = voltas * 2 * math.pi * i / passos
        x = (R - r) * math.cos(t) + d * math.cos((R - r) / r * t)
        y = (R - r) * math.sin(t) - d * math.sin((R - r) / r * t)
        pts.append(f"{cx+x:.1f},{cy+y:.1f}")
    return f'<polyline points="{" ".join(pts)}" fill="none" stroke="{cor}" stroke-opacity="{op}" stroke-width="{larg}"/>'

def cedula(cx=860, cy=900, k=1.15):
    """Simbolo do dolar gravado, com rosetas de cedula em volta."""
    g = "".join([guilhoche(cx, cy, 300*k, 73*k, 140*k, 73, VIVO, .09),
                 guilhoche(cx, cy, 200*k, 47*k, 95*k, 47, OURO, .10, 1.2),
                 guilhoche(cx, cy, 380*k, 91*k, 60*k, 91, VIVO, .07, 1)])
    linhas = "".join(f'<line x1="0" x2="1080" y1="{y}" y2="{y-260}" stroke="{VIVO}" stroke-opacity=".03" stroke-width="2"/>' for y in range(-100, 1700, 26))
    simbolo = (f'<text x="{cx}" y="{cy+80*k/.82}" text-anchor="middle" font-family="Archivo" font-weight="850" font-size="{250*k/.82:.0f}" '
               f'fill="none" stroke="{OURO}" stroke-opacity=".20" stroke-width="3">$</text>')
    return _svg(linhas + g + simbolo)

def moeda_btc(cx=870, cy=910, R=225):
    defs = (f'<radialGradient id="mo" cx=".35" cy=".3" r=".9"><stop offset="0" stop-color="#F3CF7A"/><stop offset=".55" stop-color="{OURO}"/><stop offset="1" stop-color="#7A5412"/></radialGradient>'
            f'<radialGradient id="br" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{OURO}" stop-opacity=".35"/><stop offset="1" stop-color="{OURO}" stop-opacity="0"/></radialGradient>'
            '<clipPath id="cm"><circle cx="0" cy="0" r="1"/></clipPath>')
    # malha "quantica": pontos ligados
    r = random.Random(9); nos = [(r.uniform(0, 1080), r.uniform(420, 1350)) for _ in range(46)]
    malha = []
    for i, (x, y) in enumerate(nos):
        for (a, b) in nos[i+1:]:
            if math.hypot(x-a, y-b) < 175:
                malha.append(f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{a:.0f}" y2="{b:.0f}" stroke="{VIVO}" stroke-opacity=".10" stroke-width="1.5"/>')
        malha.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="4" fill="{VIVO}" fill-opacity=".22"/>')
    serrilha = "".join(f'<line x1="{cx+(R-16)*math.cos(a):.1f}" y1="{cy+(R-16)*math.sin(a):.1f}" x2="{cx+(R-4)*math.cos(a):.1f}" y2="{cy+(R-4)*math.sin(a):.1f}" stroke="#7A5412" stroke-width="4" stroke-opacity=".6"/>'
                       for a in [k*2*math.pi/90 for k in range(90)])
    b = (f'<g transform="translate({cx},{cy}) rotate(-14) scale({R/300:.3f})">'
         f'<rect x="-52" y="-150" width="20" height="300" rx="6" fill="#7A5412" fill-opacity=".85"/>'
         f'<rect x="10" y="-150" width="20" height="300" rx="6" fill="#7A5412" fill-opacity=".85"/>'
         f'<text x="0" y="98" text-anchor="middle" font-family="Archivo" font-weight="900" font-stretch="100%" font-size="290" fill="#7A5412" fill-opacity=".9">B</text></g>')
    moeda = (f'<circle cx="{cx}" cy="{cy}" r="{R*1.7}" fill="url(#br)"/>'
             f'<circle cx="{cx+14}" cy="{cy+18}" r="{R}" fill="#000" opacity=".35"/>'
             f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="url(#mo)"/>{serrilha}'
             f'<circle cx="{cx}" cy="{cy}" r="{R-46}" fill="none" stroke="#7A5412" stroke-opacity=".5" stroke-width="5"/>{b}')
    seta = (f'<path d="M 560 700 C 640 820, 660 900, 640 1010" fill="none" stroke="{QUEDA}" stroke-width="10" stroke-linecap="round" stroke-dasharray="2 22" opacity=".8"/>'
            f'<path d="M 612 990 L 640 1040 L 670 992" fill="none" stroke="{QUEDA}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round" opacity=".8"/>')
    return _svg("".join(malha) + f'<g opacity=".9">{moeda}</g>', defs)

def gangorra():
    """Para o post claro: setas cruzadas enormes, bolsa caindo e dolar subindo."""
    defs = ('<linearGradient id="sv" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#2FCB8F" stop-opacity="0"/><stop offset="1" stop-color="#2FCB8F" stop-opacity=".22"/></linearGradient>'
            '<linearGradient id="sq" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#B93A26" stop-opacity="0"/><stop offset="1" stop-color="#B93A26" stop-opacity=".16"/></linearGradient>')
    corpo = ('<path d="M -40 1330 L 760 560 L 700 500 L 1000 430 L 930 730 L 870 670 L 70 1440 Z" fill="url(#sv)"/>'
             '<path transform="translate(0,-130)" d="M -40 360 L 820 1120 L 880 1060 L 980 1350 L 680 1300 L 740 1240 L -120 480 Z" fill="url(#sq)"/>')
    return _svg(corpo, defs)

def brilho_tela():
    defs = (f'<radialGradient id="bt" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{VIVO}" stop-opacity=".30"/><stop offset="1" stop-color="{VIVO}" stop-opacity="0"/></radialGradient>')
    pontos = "".join(f'<circle cx="{x}" cy="{y}" r="2.2" fill="#fff" fill-opacity=".07"/>' for x in range(30, 1080, 40) for y in range(470, 1350, 40))
    return _svg(pontos + '<ellipse cx="540" cy="820" rx="640" ry="360" fill="url(#bt)"/>', defs)

def grafico_alta(semente=5):
    """Mesmo grafico, mas subindo no fim (dia de alta)."""
    return grafico_queda(cor=VIVO, semente=semente, subir=True)

def colunas():
    """Fachada de colunas (Banco Central, governo, juros), no canto de baixo."""
    cor = "#F2F8F5"; x0, base, larg = 520, 1180, 560
    fr = (f'<polygon points="{x0-20},{base-470} {x0+larg/2},{base-600} {x0+larg+20},{base-470}" fill="none" stroke="{cor}" stroke-width="3"/>'
          f'<rect x="{x0-20}" y="{base-470}" width="{larg+40}" height="26" fill="none" stroke="{cor}" stroke-width="3"/>')
    cols = "".join(f'<rect x="{x0+12+i*(larg-24)/5:.0f}" y="{base-430}" width="44" height="400" rx="4" fill="none" stroke="{cor}" stroke-width="3"/>'
                   f'<line x1="{x0+20+i*(larg-24)/5:.0f}" x2="{x0+20+i*(larg-24)/5:.0f}" y1="{base-420}" y2="{base-40}" stroke="{cor}" stroke-opacity=".5"/>'
                   f'<line x1="{x0+36+i*(larg-24)/5:.0f}" x2="{x0+36+i*(larg-24)/5:.0f}" y1="{base-420}" y2="{base-40}" stroke="{cor}" stroke-opacity=".5"/>' for i in range(6))
    deg = "".join(f'<rect x="{x0-20-k*18}" y="{base-30+k*16}" width="{larg+40+k*36}" height="16" fill="none" stroke="{cor}" stroke-width="2"/>' for k in range(3))
    return _svg(f'<g opacity=".10">{fr}{cols}{deg}</g>')

def globo(cx=860, cy=1040, R=330):
    """Globo de meridianos: mercado la fora, dolar, exterior."""
    l = [f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{VIVO}" stroke-width="2.5"/>']
    for k in range(1, 6):
        rx = R * math.cos(k * math.pi / 12)
        l.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx:.0f}" ry="{R}" fill="none" stroke="{VIVO}" stroke-width="1.6"/>')
    for k in range(-5, 6):
        y = cy + R * math.sin(k * math.pi / 12); w = R * math.cos(k * math.pi / 12)
        l.append(f'<line x1="{cx-w:.0f}" x2="{cx+w:.0f}" y1="{y:.0f}" y2="{y:.0f}" stroke="{VIVO}" stroke-width="1.6"/>')
    arco = (f'<path d="M {cx-R-60} {cy+40} Q {cx} {cy-R-180} {cx+R+40} {cy-120}" fill="none" stroke="{OURO}" stroke-width="3" stroke-dasharray="3 16" stroke-linecap="round"/>')
    return _svg(f'<g opacity=".16">{"".join(l)}</g><g opacity=".45">{arco}</g>')

def velas(semente=11):
    r = random.Random(semente); p = 40.0; out = []
    for i in range(34):
        ab = p; p = max(8, p + (r.random() - .42) * 6); fe = p
        x = 10 + i * 1080 / 34; y = lambda v: 1340 - v * 4.1
        cor = VIVO if fe >= ab else "#9FD9C1"; bw = 13
        out.append(f'<line x1="{x+bw/2:.1f}" y1="{y(max(ab,fe)+2):.0f}" x2="{x+bw/2:.1f}" y2="{y(min(ab,fe)-2):.0f}" stroke="{cor}" stroke-width="2"/>'
                   f'<rect x="{x:.1f}" y="{y(max(ab,fe)):.0f}" width="{bw}" height="{max(abs(ab-fe)*4.1,3):.0f}" rx="2" fill="{cor}"/>')
    return _svg(f'<g opacity=".10">{"".join(out)}</g>')

FUNDOS = {"queda": grafico_queda, "alta": grafico_alta, "dolar": cedula, "bitcoin": moeda_btc,
          "sobe-desce": gangorra, "tela": brilho_tela, "governo": colunas, "exterior": globo, "velas": velas,
          "nenhum": lambda: ""}
