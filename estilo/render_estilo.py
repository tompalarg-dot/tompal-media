"""Tompal · estilo IG v2 (dic-2026). Arma posts (1080x1350) e historias (1080x1920)
a partir de una FOTO CON FONDO REAL (escena) + un spec JSON. Todo el texto lo pone
este script con tipografías reales: la IA nunca escribe texto.
Uso: python3 render_estilo.py spec.json salida.png
spec = {
 "formato": "post" | "historia",
 "foto": "ruta.jpg",            # escena completa (producto integrado), se usa a sangre (cover)
 "kicker": "Rutina · Noche",     # chiquito, mayúsculas espaciadas
 "titulo": "Poros limpios,",     # Fraunces
 "titulo_italica": "piel sin brillo",  # 2da línea en itálica terracota
 "alinear": "izq" | "centro",
 "notas": [ {"texto":"AHA + BHA<br>que limpian el poro","x":60,"y":520,"rot":-4,
             "a":[430,880]} ],   # a = punto del producto al que apunta la flechita
 "cta": "Respondé “POROS”", "cta2": "y te contamos cómo usarlo",   # opcional (historias)
 "web": true,                     # tompal.com.ar abajo
 "tono": "oscuro" | "claro",      # color del texto según el fondo
 "variante": "flechitas" | "editorial" | "lista" | "marco" | "frase"   (ver README: hay que ROTARLAS)
   flechitas = título + 2-3 notas manuscritas con flechas (default)
   editorial = escena a sangre, título grande + "bajada" (1 línea), sin notas
   lista     = título + "pasos": ["...","..."] numerados (3-4), sobre un velo suave arriba
   marco     = foto enmarcada con borde crema (tipo revista): título + bajada arriba, foto abajo
   frase     = una frase/pregunta grande centrada sobre la foto oscurecida (ideal historias)
}"""
import sys, json, math, asyncio, os, http.server, threading, functools
D = os.path.dirname(os.path.abspath(__file__))
CSS = """
@font-face{font-family:Fraunces;src:url(fonts/fraunces-latin-full-normal.woff2);font-weight:100 900}
@font-face{font-family:Fraunces;src:url(fonts/fraunces-latin-full-italic.woff2);font-weight:100 900;font-style:italic}
@font-face{font-family:Caveat;src:url(fonts/caveat-latin-700-normal.woff2);font-weight:700}
@font-face{font-family:DMSans;src:url(fonts/dm-sans-latin-500-normal.woff2);font-weight:500}
*{margin:0;padding:0;box-sizing:border-box}body{width:1080px;overflow:hidden}
.c{position:relative;width:1080px;background-size:cover;background-position:center;color:var(--t)}
.kick{position:absolute;font-family:DMSans;font-weight:500;font-size:22px;letter-spacing:.32em;text-transform:uppercase}
.h{position:absolute;font-family:Fraunces;font-weight:380;line-height:.98;letter-spacing:-.02em;font-variation-settings:"SOFT" 50,"opsz" 144}
.h i{display:block;font-style:italic;font-weight:330;color:var(--acc);font-variation-settings:"SOFT" 100,"WONK" 1,"opsz" 144}
.note{position:absolute;font-family:Caveat;font-weight:700;font-size:50px;line-height:1;white-space:nowrap}
svg{position:absolute;left:0;top:0;overflow:visible}svg path{fill:none;stroke:var(--t);stroke-width:3.2;stroke-linecap:round;stroke-linejoin:round}
.logo{position:absolute;width:150px}
.baj{position:absolute;font-family:DMSans;font-weight:500;font-size:30px;line-height:1.35;letter-spacing:.01em}
.pas{position:absolute;font-family:Fraunces;font-weight:380;font-size:46px;line-height:1.15}
.pas div{display:flex;gap:22px;margin-bottom:22px}.pas b{font-style:italic;font-weight:330;color:var(--acc);min-width:44px}
.fr{position:absolute;left:70px;right:70px;font-family:Fraunces;font-weight:360;line-height:1.05;letter-spacing:-.02em;text-align:center;font-variation-settings:"SOFT" 60,"opsz" 144}.web{position:absolute;font-family:DMSans;font-weight:500;font-size:20px;letter-spacing:.28em;text-transform:uppercase}
"""
def flecha(x0, y0, x1, y1, curva=0.28):
    mx, my = (x0+x1)/2, (y0+y1)/2; dx, dy = x1-x0, y1-y0
    cx, cy = mx - dy*curva, my + dx*curva
    a = math.atan2(y1-cy, x1-cx); L = 28
    h1 = (x1-L*math.cos(a-0.45), y1-L*math.sin(a-0.45)); h2 = (x1-L*math.cos(a+0.45), y1-L*math.sin(a+0.45))
    return f'<path d="M{x0:.0f} {y0:.0f} Q {cx:.0f} {cy:.0f}, {x1:.0f} {y1:.0f}"/><path d="M{h1[0]:.0f} {h1[1]:.0f} L{x1:.0f} {y1:.0f} L{h2[0]:.0f} {h2[1]:.0f}"/>'
def html(s):
    H = 1350 if s.get('formato','post') == 'post' else 1920
    claro = s.get('tono') == 'claro'; t = '#fff8f2' if claro else '#2e211a'; acc = '#f3d9c4' if claro else '#9a5a3c'
    cen = s.get('alinear') == 'centro' or H == 1920
    foto = os.path.abspath(s['foto']); v = s.get('variante', 'flechitas')
    if v == 'frase': claro = True; t = '#fff8f2'; acc = '#f3d9c4'
    o = [f'<html><head><meta charset=utf-8><style>{CSS}</style></head><body><span style="position:absolute;opacity:0;font-family:Caveat;font-weight:700">a</span><span style="position:absolute;opacity:0;font-family:Fraunces">a</span><div class=c style="height:{H}px;--t:{t};--acc:{acc};background-image:url(file://{foto})">']
    if v == 'marco':
        pad = 54; top_img = 560 if H == 1920 else 470
        o = [f'<html><head><meta charset=utf-8><style>{CSS}</style></head><body><span style="position:absolute;opacity:0;font-family:Caveat;font-weight:700">a</span><span style="position:absolute;opacity:0;font-family:Fraunces">a</span><div class=c style="height:{H}px;--t:#2e211a;--acc:#9a5a3c;background:#f4ede4">',
             f'<div style="position:absolute;left:{pad}px;right:{pad}px;top:{top_img}px;bottom:{pad + (60 if H==1350 else 90)}px;background:url(file://{foto}) center/cover;border-radius:6px"></div>',
             f'<img class=logo src=logo.png style="left:465px;top:{150 if H==1920 else 60}px">',
             f'<div class=h style="left:50px;right:50px;text-align:center;top:{300 if H==1920 else 160}px;font-size:{s.get("tam_titulo",96)}px">{s.get("titulo","")}<i>{s.get("titulo_italica","")}</i></div>']
        if s.get('bajada'): o.append(f'<div class=baj style="left:90px;right:90px;text-align:center;top:{top_img-70}px;color:#6b5547">{s["bajada"]}</div>')
        o.append(f'<div class=web style="left:0;right:0;text-align:center;bottom:{26 if H==1350 else 40}px;color:#6b5547">tompal.com.ar</div>')
        o.append('</div></body></html>'); return ''.join(o), H
    if v == 'frase':
        o.append('<div style="position:absolute;inset:0;background:rgba(30,22,17,.42)"></div>')
        o.append(f'<img class=logo src=logo.png style="left:465px;top:{150 if H==1920 else 70}px;filter:invert(1) brightness(2)">')
        o.append(f'<div class=fr style="top:{560 if H==1920 else 380}px;font-size:{s.get("tam_titulo",104 if H==1920 else 96)}px;color:#fff8f2">{s.get("titulo","")}<i style="display:block;font-style:italic;color:#f3d9c4">{s.get("titulo_italica","")}</i></div>')
        if s.get('bajada'): o.append(f'<div class=baj style="left:110px;right:110px;text-align:center;bottom:{360 if H==1920 else 170}px;color:#fff8f2">{s["bajada"]}</div>')
        if s.get('cta'): o.append(f'<div class=h style="left:60px;right:60px;bottom:{170 if H==1920 else 90}px;text-align:center;font-size:52px;color:#fff"><i style="color:#f3d9c4">{s["cta"]}</i>{s.get("cta2","")}</div>')
        o.append('</div></body></html>'); return ''.join(o), H
    if v == 'lista':
        o.append(f'<div style="position:absolute;left:0;right:0;top:0;height:{int(H*.62)}px;background:linear-gradient(rgba(247,241,233,.88) 55%,rgba(247,241,233,0))"></div>')
    lg = 'logo.png'
    if cen: o.append(f'<img class=logo src={lg} style="left:465px;top:{150 if H==1920 else 70}px;{"filter:invert(1) brightness(2)" if claro else ""}">')
    else: o.append(f'<img class=logo src={lg} style="left:70px;top:66px;{"filter:invert(1) brightness(2)" if claro else ""}">')
    ty = 300 if H == 1920 else (200 if cen else 84)
    if s.get('kicker'):
        pos = 'left:0;right:0;text-align:center' if cen else 'right:70px'
        o.append(f'<div class=kick style="{pos};top:{ty}px">{s["kicker"]}</div>')
    fs = s.get('tam_titulo', 128 if H == 1920 else 118)
    pos = 'left:40px;right:40px;text-align:center' if cen else 'left:66px'
    top = ty + 70 if H == 1920 else (ty + 60 if cen else 170)
    o.append(f'<div class=h style="{pos};top:{top}px;font-size:{fs}px">{s.get("titulo","")}<i>{s.get("titulo_italica","")}</i></div>')
    if v == 'editorial' and s.get('bajada'):
        o.append(f'<div class=baj style="{pos};top:{top + int(fs*2.15)}px;max-width:860px">{s["bajada"]}</div>')
    if v == 'lista':
        items = ''.join(f'<div><b>{i+1:02d}</b><span>{p}</span></div>' for i, p in enumerate(s.get('pasos', [])))
        o.append(f'<div class=pas style="left:{"110px;right:110px" if cen else "66px;right:120px"};top:{top + int(fs*2.25)}px">{items}</div>')
    arr = []
    for n in (s.get('notas', []) if v == 'flechitas' else []):
        o.append(f'<div class=note style="left:{n["x"]}px;top:{n["y"]}px;transform:rotate({n.get("rot",0)}deg);text-align:{n.get("align","left")}">{n["texto"]}</div>')
        if n.get('a'):
            sx, sy = n.get('desde', [n['x'] + 80, n['y'] + 50 * (n['texto'].count('<br>') + 1) + 25])
            arr.append(flecha(sx, sy, *n['a'], n.get('curva', 0.28)))
    o.append(f'<svg width=1080 height={H}>{"".join(arr)}</svg>')
    if s.get('cta'):
        o.append(f'<div style="position:absolute;left:0;right:0;bottom:0;height:520px;background:linear-gradient(rgba(46,33,26,0),rgba(46,33,26,.62))"></div>')
        o.append(f'<div class=h style="left:60px;right:60px;bottom:130px;text-align:center;font-size:58px;color:#fff"><i style="color:#f3d9c4">{s["cta"]}</i>{s.get("cta2","")}</div>')
    if s.get('web', H == 1350):
        o.append(f'<div class=web style="left:70px;bottom:52px;color:#fff;text-shadow:0 1px 8px rgba(0,0,0,.3)">tompal.com.ar</div>')
    o.append('</div></body></html>'); return o and ''.join(o), H
async def shot(page_html, H, out):
    from playwright.async_api import async_playwright
    p_ = os.path.join(D, '_tmp_render.html'); open(p_, 'w').write(page_html)
    async with async_playwright() as p:
        exe = '/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None
        b = await p.chromium.launch(executable_path=exe, args=['--allow-file-access-from-files'])
        pg = await b.new_page(viewport={'width': 1080, 'height': H})
        await pg.goto('file://' + p_); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(300)
        ok = await pg.evaluate('document.fonts.check("40px Fraunces") && document.fonts.check("40px Caveat")')
        if not ok: raise SystemExit('ERROR: no cargaron las tipografías')
        await pg.screenshot(path=out, type='png'); await b.close()
if __name__ == '__main__':
    s = json.load(open(sys.argv[1])); h, H = html(s); asyncio.run(shot(h, H, sys.argv[2])); print('ok', sys.argv[2])
