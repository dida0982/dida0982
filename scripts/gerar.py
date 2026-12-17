"""Gera as imagens e o README do perfil a partir dos dados do portfólio.

Uso: python3 scripts/gerar.py CAMINHO_DO_PORTFOLIO [quadro ...]
Precisa de Python com playwright e Pillow, do Node.js e do ffmpeg.
Os textos vêm de scripts/dados.mjs do portfólio, para o site e o perfil dizerem sempre a mesma coisa.
"""
import json, pathlib, re, shutil, subprocess, sys
from PIL import Image
from playwright.sync_api import sync_playwright

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SITE = pathlib.Path(sys.argv[1]).resolve()
SO = set(sys.argv[2:])
IMG = RAIZ / 'assets'; IMG.mkdir(exist_ok=True)
TMP = pathlib.Path('/tmp/perfil'); shutil.rmtree(TMP, ignore_errors=True); TMP.mkdir()
URL = 'https://dida0982.github.io'
D = json.loads(subprocess.run(['node', '--input-type=module', '-e', f"import('{SITE}/scripts/dados.mjs').then(m=>console.log(JSON.stringify(m)))"], capture_output=True, text=True, check=True).stdout)
P = {p['id']: p for p in D['P']}
s = lambda caminho: f'file://{SITE}/{caminho}'
limpo = lambda h: re.sub('<[^>]+>', '', h)

CSS = f'''@font-face{{font-family:A;src:url({s("fontes/archivo.woff2")});font-weight:100 900;font-stretch:62% 125%}}
*{{box-sizing:border-box;margin:0;padding:0;min-width:0}}body{{font:400 25px/1.5 A;color:#f7f1ea;width:VAOpx}}
.q{{position:relative;width:VAOpx;overflow:hidden;background:#000}}.t{{background:transparent}}
h1,h2{{font-stretch:125%;font-weight:800;line-height:1;letter-spacing:-.028em;text-wrap:balance}}h1{{font-weight:850;line-height:.9;letter-spacing:-.035em}}
h3{{font-stretch:120%;font-weight:750;line-height:1.12;letter-spacing:-.015em}}ul,ol{{list-style:none}}img{{display:block}}
.fraco{{color:#b9b0a7}}.brasa{{color:#ff9a4d}}
.tags{{display:flex;flex-wrap:wrap;gap:10px 26px;font-size:22px;color:#b9b0a7}}.tags li{{display:flex;gap:9px;align-items:center}}.tags img{{width:23px;height:23px}}
svg.i{{fill:none;stroke:#ff9a4d;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}}'''

nav = None
def foto(nome, vao, corpo, css='', transparente=False, escala=1.5):
    """Desenha o HTML e devolve o PNG. Sem altura fixa, a imagem tem o tamanho do conteúdo."""
    pg = nav.new_page(viewport={'width': vao, 'height': 900}, device_scale_factor=escala)
    arq = TMP / f'{nome}.html'
    arq.write_text(f'<meta charset="utf-8"><style>{CSS.replace("VAO", str(vao))}{css}</style><div class="q {"t" if transparente else ""}">{corpo}</div>')
    pg.goto(f'file://{arq}'); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(120)
    saida = TMP / f'{nome}.png'; pg.locator('.q').screenshot(path=saida, omit_background=True); pg.close(); return saida

def webp(png, nome, q=90):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', png, '-c:v', 'libwebp', '-quality', str(q), IMG / f'{nome}.webp'], check=True)

def cena(nome, video, tam, texto, css, corte, seg=4, fps=12, q=70, filtro=''):
    """Vídeo em loop com o texto por cima, mais uma versão parada para quem reduz movimento."""
    W, H = tam
    png = foto(nome, W, texto, f'.q{{height:{H}px}}' + css, True, 1)
    n = seg + 1
    fc = (f'[0:v]fps={fps},{corte}{filtro},split[a][b];[a]trim=1:{n},setpts=PTS-STARTPTS,fps={fps},settb=1/{fps}[x];[b]trim=0:1,setpts=PTS-STARTPTS,fps={fps},settb=1/{fps}[y];'
          f'[x][y]xfade=transition=fade:duration=1:offset={seg - 1}[v];[v][1:v]overlay,format=yuv420p')
    pasta = TMP / f'quadros-{nome}'; pasta.mkdir()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-t', str(n + .2), '-i', SITE / f'videos/{video}.mp4', '-i', png, '-filter_complex', fc.replace('yuv420p', 'rgb24'), pasta / '%03d.png'], check=True)
    # todo quadro é gravado inteiro (kmax=1): reaproveitar pedaços do anterior deixava quadradinhos nas áreas escuras
    fotos = [Image.open(f).convert('RGB') for f in sorted(pasta.glob('*.png'))]
    fotos[0].save(IMG / f'{nome}.webp', save_all=True, append_images=fotos[1:], duration=round(1000 / fps), loop=0, quality=q, method=4, kmin=0, kmax=1)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SITE / f'videos/{video}.mp4', '-i', png, '-filter_complex', f'[0:v]{corte}[v];[v][1:v]overlay', '-frames:v', '1', '-c:v', 'libwebp', '-quality', '84', IMG / f'{nome}-parado.webp'], check=True)

def tag(x):
    i = D['TI'].get(x); return f'<li>{f"<img src={chr(34)}{s(f"img/icons/{i}.svg")}{chr(34)}>" if i else ""}{x}</li>'

quer = lambda nome: not SO or nome in SO
DESTAQUES = [('economia', '94%', 'das 67 perguntas de teste com o comportamento esperado, resultado da equipe', '#3a2d0d'),
             ('healthcheck', '75,5%', 'de acurácia em 200 alegações separadas só para o teste', '#f3f5f7'),
             ('broadcast', 'No ar', 'com demo aberta e os dados de cada cliente isolados por regra do banco', '#1c1e1f')]
outros = sorted([p for p in D['P'] if p['id'] not in [d[0] for d in DESTAQUES]], key=lambda p: p['d'], reverse=True)

with sync_playwright() as pw:
    nav = pw.chromium.launch(executable_path=shutil.which('google-chrome') or None)
    papel = 'Desenvolvedor de IA aplicada<br>e backend em Python, em Brasília.'
    if quer('banner'):
        t = f'<div class="x"><h1>Guilherme<br>Barros</h1><p>{papel}</p></div>'
        limpa = ',hqdn3d=3:2:8:8'
        cena('banner', 'buraco-negro', (1280, 560), t, '.x{position:absolute;left:60px;top:118px}h1{font-size:104px}p{margin-top:32px;font-size:29px;line-height:1.35}', 'scale=1280:720,crop=1280:560:0:28', 5, 12, 68, limpa)
        cena('banner-m', 'buraco-negro', (720, 960), '<i></i>' + t, 'i{position:absolute;inset:360px 0 0;background:linear-gradient(transparent,#000 45%)}.x{position:absolute;left:44px;bottom:60px}h1{font-size:101px}p{margin-top:34px;font-size:36px;line-height:1.35}', 'scale=1138:640,crop=720:640:418:0,pad=720:960:0:0:black', 5, 12, 64, limpa)
    if quer('frase'):
        t = '<i></i><h2>Construo sistemas de IA que mostram de onde tiram cada resposta.</h2>'
        c = 'i{position:absolute;inset:0;background:linear-gradient(0deg,#000 0,rgb(0 0 0/.7) 34%,transparent 78%)}'
        cena('frase', 'travessia', (1280, 560), t, c + 'h2{position:absolute;left:60px;bottom:52px;font-size:70px;width:1040px}', 'scale=1280:720,crop=1280:560:0:60', 4, 10, 62, ',hqdn3d=4:3:6:6')
        cena('frase-m', 'travessia', (720, 800), t, c + 'h2{position:absolute;left:44px;bottom:48px;font-size:60px;width:640px}', 'scale=1422:800,crop=720:800:340:0', 4, 10, 62, ',hqdn3d=4:3:6:6')
    if quer('rota'):
        itens = lambda: ''.join(f'<li class="p{i + 1}"><div class="o"><img src="{s(f"img/planetas/{i + 1}.webp")}"></div><div class="d"><p class="brasa">{r["q"]}</p><h3>{r["t"]}</h3><p class="fraco">{r["f"]}</p></div></li>' for i, r in enumerate(D['ROTA']))
        ceu = '.q{background:#000 radial-gradient(1.5px 1.5px at 30px 40px,#fff9,transparent),#000}.q::before{content:"";position:absolute;inset:0;opacity:.6;background-image:radial-gradient(1.5px 1.5px at 30px 40px,#fff,transparent),radial-gradient(2px 2px at 190px 120px,#ffe6cf,transparent),radial-gradient(1.5px 1.5px at 330px 260px,#bfe9ff,transparent),radial-gradient(1.5px 1.5px at 90px 310px,#fff,transparent);background-size:470px 370px}.q>*{position:relative}.brasa{font-weight:600}'
        caminho = '<svg viewBox="0 0 1200 400" preserveAspectRatio="none"><path fill="none" stroke="#f7f1ea99" stroke-width="2.4" d="M0 372 C60 352 70 330 100 312 C180 262 220 236 300 226 S430 238 500 214 S630 128 700 138 S830 226 900 218 S1040 168 1100 164 S1180 170 1200 172"/></svg>'
        webp(foto('rota', 1280, f'<h2>A viagem até aqui</h2><div class="r">{caminho}<ol>{itens()}</ol></div>', ceu + '''.q{padding:56px 34px 52px}h2{font-size:70px;padding-left:26px}.r{position:relative;margin-top:10px}svg{position:absolute;inset:0 0 auto;width:100%;height:360px}
ol{position:relative;display:grid;grid-template-columns:repeat(6,1fr)}.o{position:relative;height:360px}.o img{position:absolute;left:50%;top:var(--y);width:calc(360px*var(--t));transform:translate(-50%,-50%)}.d{text-align:center;padding:8px 8px 0;font-size:20.5px;line-height:1.38}h3{font-size:25px;margin:4px 0 8px;text-wrap:balance;letter-spacing:-.02em}.d .fraco{text-wrap:balance}
.p1{--y:78%;--t:.21}.p2{--y:56.5%;--t:.28}.p3{--y:53.5%;--t:.36}.p4{--y:34.5%;--t:.42}.p5{--y:54.5%;--t:.7}.p6{--y:41%;--t:.54}'''), 'rota')
        webp(foto('rota-m', 720, f'<h2>A viagem até aqui</h2><ol>{itens()}</ol>', ceu + '''.q{padding:60px 40px 64px 24px}h2{font-size:64px;padding-left:20px;margin-bottom:44px}ol{display:grid;gap:34px}ol::before{content:"";position:absolute;left:114px;top:80px;bottom:120px;width:3px;background:#f7f1ea66}li{display:grid;grid-template-columns:230px 1fr;gap:24px;align-items:center}
.o{position:relative;display:grid;place-items:center}.o img{width:var(--t);margin:var(--k,0) 0}.d{font-size:31px;line-height:1.36}h3{font-size:39px;margin:2px 0 8px}.p1{--t:130px}.p2{--t:150px}.p3{--t:176px}.p4{--t:196px}.p5{--t:290px;--k:-40px}.p6{--t:226px}''', escala=1), 'rota-m')
    if quer('projetos'):
        t = '<i></i><h2>Projetos</h2>'
        c = 'i{position:absolute;inset:0;background:linear-gradient(0deg,rgb(0 0 0/.85),transparent 62%)}'
        cena('projetos', 'cidade', (1280, 500), t, c + 'h2{position:absolute;left:52px;bottom:54px;font-size:158px;letter-spacing:-.045em}', 'scale=1280:720,crop=1280:500:0:150', 4, 10, 60, ',hqdn3d=3:2:6:6')
        cena('projetos-m', 'cidade', (720, 620), t, c + 'h2{position:absolute;left:38px;bottom:52px;font-size:124px;letter-spacing:-.045em}', 'scale=1102:620,crop=720:620:230:0', 4, 10, 58, ',hqdn3d=3:2:6:6')
    for id_, numero, legenda, cor in DESTAQUES:
        if not quer('casos'): break
        p = P[id_]
        corpo = f'<div class="f" style="background:{cor}"><img src="{s(D["IMG"][p["img"]])}"></div><div class="c"><h3>{p["t"]}</h3><p>{p["w"]}</p><div class="n"><b>{numero}</b><span>{legenda}</span></div><ul class="tags">{"".join(map(tag, p["k"]))}</ul></div>'
        base = '.q{background:#0c0b0a;display:grid}.f img{width:100%}.f{display:flex;align-items:center}.n{display:grid;grid-template-columns:auto 1fr;align-items:center;border-block:1px solid #2a2622}.n b{color:#ffd21f;font-stretch:125%;font-weight:800;letter-spacing:-.03em;line-height:1}'
        webp(foto(f'caso-{id_}', 1280, corpo, base + '.q{grid-template-columns:600px 1fr}.c{padding:46px 48px}h3{font-size:46px;margin-bottom:16px}.c>p{font-size:22.5px;line-height:1.46}.n{gap:22px;margin:24px 0;padding:20px 0}.n b{font-size:54px}.n span{font-size:21px;line-height:1.35}.tags{font-size:20.5px;gap:10px 22px}'), f'caso-{id_}')
        webp(foto(f'caso-{id_}-m', 720, corpo, base + '.c{padding:44px 44px 52px}h3{font-size:58px;margin-bottom:20px}.c>p{font-size:32px;line-height:1.42}.n{gap:26px;margin:32px 0;padding:28px 0}.n b{font-size:70px}.n span{font-size:29px;line-height:1.32}.tags{font-size:29px;gap:14px 30px}.tags img{width:31px;height:31px}', escala=1), f'caso-{id_}-m')
    if quer('outros'):
        for p in outros:
            area = D['L'][p['l']]
            corpo = f'<h3>{p["t"]}</h3><p class="fraco">{p["r"]}</p><p class="a">{area["n"]}</p><svg width="22" height="22" viewBox="0 0 22 22"><path d="M7 3l8 8-8 8" fill="none" stroke="#f7f1ea" stroke-width="2.6"/></svg>'
            webp(foto(f'linha-{p["id"]}', 1280, corpo, f'.q{{display:grid;grid-template-columns:490px 1fr 170px 22px;gap:24px;align-items:center;min-height:104px;padding:16px 36px;border-bottom:1px solid #2a2622}}h3{{font-size:33px}}p{{font-size:23px;line-height:1.35}}.a{{color:{area["c"]};font-size:21.5px}}'), f'linha-{p["id"]}')
            webp(foto(f'linha-{p["id"]}-m', 720, corpo, f'.q{{display:grid;grid-template-columns:1fr 26px;gap:6px 20px;align-items:center;padding:32px 40px;border-bottom:2px solid #2a2622}}h3{{font-size:43px;grid-column:1}}p{{font-size:31px;line-height:1.35;grid-column:1}}.a{{color:{area["c"]};font-size:28px}}svg{{grid-column:2;grid-row:1/4;width:30px;height:30px}}', escala=1), f'linha-{p["id"]}-m')
    if quer('sobre'):
        corpo = f'''<div class="v"></div><div class="b"><h2>Quem está no capacete</h2><div class="e"><img src="{s("img/guilherme.webp")}"><p>RAG que cita as fontes, agentes que conferem uns aos outros e APIs em FastAPI.</p></div>
<dl><div><dt>Residência em IA Brasília, turma 2</dt><dd>Instituto Eldorado com a UnB, em andamento</dd></div><div><dt>Engenharia de Software</dt><dd>IESB, em andamento</dd></div><div><dt>Análise e Desenvolvimento de Sistemas</dt><dd>IESB, concluído</dd></div></dl></div>'''
        v = f'url({s("videos/astronauta.webp")})'
        base = 'dl div{border-top:1px solid #2a2622}dt{font-weight:700}dd{color:#b9b0a7}.e{display:flex;align-items:center}.e img{flex:none;border-radius:50%}'
        webp(foto('sobre', 1280, corpo, base + f'.q{{display:grid;grid-template-columns:610px 1fr;height:700px}}.v{{background:linear-gradient(90deg,transparent 66%,#000),{v} 50% 50%/auto 100%}}.b{{align-self:center;padding:0 56px 0 24px}}h2{{font-size:56px}}.e{{gap:24px;margin:30px 0}}.e img{{width:116px}}.e p{{font-size:23px;line-height:1.42}}dl div{{padding:14px 0}}dt{{font-size:25px;line-height:1.3}}dd{{font-size:22px}}'), 'sobre')
        webp(foto('sobre-m', 720, corpo, base + f'.v{{height:560px;background:linear-gradient(transparent 60%,#000),{v} 50% 50%/auto 100%}}.b{{padding:8px 44px 56px}}h2{{font-size:64px}}.e{{gap:30px;margin:38px 0}}.e img{{width:170px}}.e p{{font-size:31px;line-height:1.38}}dl div{{padding:22px 0}}dt{{font-size:34px;line-height:1.25}}dd{{font-size:30px}}', escala=1), 'sobre-m')
    if quer('tecnologias'):
        def ic(k):
            return f'<svg class="i" viewBox="0 0 24 24">{D["G"][k.replace("*", "")]}</svg>' if k[0] == '*' or k == 'rag' else f'<img class="i" src="{s(f"img/icons/{k}.svg")}">'
        corpo = '<h2>Tecnologias que aparecem no meu código</h2>' + ''.join(f'<section><h3>{t}</h3><ul>{"".join(f"<li>{ic(x[0])}<span>{x[1]}</span></li>" for x in its)}</ul></section>' for t, its in D['S'])
        webp(foto('tecnologias', 1280, corpo, '.q{padding:60px 60px 40px}h2{font-size:58px;max-width:1000px;margin-bottom:36px}section{display:grid;grid-template-columns:215px 1fr;gap:24px;padding:26px 0;border-top:1px solid #2a2622}h3{font-size:25px}ul{display:grid;grid-template-columns:repeat(3,1fr);gap:20px 18px}li{display:flex;gap:14px;align-items:center;font-size:23px;line-height:1.2}.i{width:34px;height:34px;flex:none}'), 'tecnologias')
        webp(foto('tecnologias-m', 720, corpo, '.q{padding:60px 44px 40px}h2{font-size:56px;margin-bottom:40px}section{padding:34px 0;border-top:1px solid #2a2622}h3{font-size:36px;margin-bottom:24px}ul{display:grid;grid-template-columns:1fr 1fr;gap:26px 20px}li{display:flex;gap:16px;align-items:center;font-size:29px;line-height:1.18}.i{width:42px;height:42px;flex:none}span{overflow-wrap:anywhere}', escala=1), 'tecnologias-m')
    if quer('contato'):
        t = '<i></i><div class="x"><h2>Vamos conversar?</h2><p>Procuro vaga em IA aplicada, backend Python ou full stack, em Brasília ou remota.</p></div>'
        cena('contato', 'lua', (1280, 640), t, 'i{position:absolute;inset:0;background:linear-gradient(90deg,rgb(0 0 0/.75),transparent 48%)}.x{position:absolute;left:60px;top:84px;width:430px}h2{font-size:62px}p{margin-top:24px;font-size:26px;line-height:1.42;width:390px}', 'scale=1280:720,crop=1280:640:0:50', 5, 10, 58, ',hqdn3d=3:2:6:6')
        cena('contato-m', 'lua', (720, 1060), t, 'i{position:absolute;inset:0 0 auto;height:560px;background:linear-gradient(#000 66%,transparent)}.x{position:absolute;left:44px;top:64px;width:630px}h2{font-size:76px}p{margin-top:28px;font-size:34px;line-height:1.4}', 'scale=1280:720,crop=720:720:250:0,pad=720:1060:0:340:black', 5, 10, 56, ',hqdn3d=3:2:6:6')
    if quer('botoes'):
        for nome, rot, cheio in [('portfolio', 'Ver o portfólio', 1), ('linkedin', 'LinkedIn', 0), ('email', 'E-mail', 0), ('whatsapp', 'WhatsApp', 0)]:
            pg = nav.new_page(viewport={'width': 500, 'height': 120}, device_scale_factor=3)
            (TMP / 'b.html').write_text(f'<meta charset="utf-8"><style>{CSS.replace("VAO", "500")}a{{display:inline-flex;align-items:center;height:44px;padding:0 22px;border-radius:6px;font-size:17px;font-weight:600;border:1px solid {"#f7f1ea" if cheio else "#8a827a"};background:{"#f7f1ea" if cheio else "#000"};color:{"#000" if cheio else "#f7f1ea"}}}b{{display:inline-block;padding:4px 2px}}a{{vertical-align:top}}</style><b><a>{rot}</a></b>')
            pg.goto(f'file://{TMP}/b.html'); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(80); png = TMP / f'b-{nome}.png'; pg.locator('b').screenshot(path=png, omit_background=True); pg.close()
            webp(png, f'botao-{nome}', 92)
    nav.close()

# ---------- README ----------
esc = lambda t: limpo(t).replace('"', '&quot;')
def quadro(nome, alt, link=None, animado=False):
    f = ''
    if animado:
        f += f'<source media="(prefers-reduced-motion: reduce) and (max-width: 1011px)" srcset="assets/{nome}-m-parado.webp"><source media="(prefers-reduced-motion: reduce)" srcset="assets/{nome}-parado.webp">'
    f += f'<source media="(max-width: 1011px)" srcset="assets/{nome}-m.webp"><img src="assets/{nome}.webp" width="100%" alt="{esc(alt)}">'
    f = f'<picture>{f}</picture>'
    return f'<a href="{link}">{f}</a>' if link else f
def endereco(p):
    m = re.search(r'href="(https://github\.com/[^"]+)"', p['e']); return m.group(1) if m else f'{URL}/#{p["id"]}'
B = [('portfolio', URL, 'Ver o portfólio'), ('linkedin', 'https://www.linkedin.com/in/guilherme-barros-6a0369209', 'LinkedIn'), ('email', 'mailto:dida0982@gmail.com', 'E-mail'), ('whatsapp', 'https://wa.me/5561991899939', 'WhatsApp')]
botoes = '<p align="center">\n' + '\n'.join(f'<a href="{u}"><img src="assets/botao-{n}.webp" height="52" alt="{a}"></a>' for n, u, a in B) + '\n</p>'
numeros = {i: f'{n} {l}' for i, n, l, _ in DESTAQUES}
partes = ['<!-- Gerado por scripts/gerar.py. Os textos vêm do portfólio (dida0982.github.io). -->',
    quadro('banner', 'Guilherme Barros, desenvolvedor de IA aplicada e backend em Python, em Brasília. Ao fundo, um buraco negro com o disco de luz em movimento.', URL, True), botoes,
    quadro('frase', 'Construo sistemas de IA que mostram de onde tiram cada resposta.', URL, True),
    quadro('rota', 'A viagem até aqui, em seis planetas. ' + ' '.join(f'{r["q"]}: {r["t"]}. {r["f"]}' for r in D['ROTA']), f'{URL}/#mapa'),
    quadro('projetos', 'Projetos', f'{URL}/#projetos', True)]
partes += [quadro(f'caso-{i}', f'{P[i]["t"]}. {P[i]["w"]} {numeros[i]}. Tecnologias: {", ".join(P[i]["k"])}.', endereco(P[i])) for i, *_ in DESTAQUES]
partes.append('\n'.join(quadro(f'linha-{p["id"]}', f'{p["t"]}: {p["r"]}. {D["L"][p["l"]]["n"]}.', endereco(p)) for p in outros))
partes += [quadro('sobre', 'Quem está no capacete: Guilherme Barros. Residente em IA em Brasília, turma 2, Instituto Eldorado com a UnB. Cursando Engenharia de Software e formado em Análise e Desenvolvimento de Sistemas, no IESB.', f'{URL}/#formacao'),
    quadro('tecnologias', 'Tecnologias que aparecem no meu código. ' + ' '.join(f'{t}: {", ".join(x[1] for x in its)}.' for t, its in D['S']), f'{URL}/#stack'),
    quadro('contato', 'Vamos conversar? Procuro vaga em IA aplicada, backend Python ou full stack, em Brasília ou remota.', f'{URL}/#contato', True), botoes,
    '<sub>Uso o Claude como par de programação em boa parte dos projetos, inclusive neste perfil, e os commits registram essa coautoria. No EconoMIA, 176 dos 619 commits são meus. Os vídeos de fundo não são de minha autoria (<a href="https://github.com/dida0982/dida0982.github.io/blob/main/CREDITOS.md">créditos</a>). <a href="docs/COMO-FOI-FEITO.md">Como este perfil foi feito</a>.</sub>']
(RAIZ / 'README.md').write_text('\n\n'.join(partes) + '\n')
print('README pronto')
