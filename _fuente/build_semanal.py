# Genera la edición SEMANAL de PULSO+ (semana 7–13 dic 2026 contra 30 nov–6 dic).
# Usa el <head> (estilos) de template.html para mantener la identidad y el cuerpo de template_semanal.html.
# Todas las cifras salen de consultas hechas el lunes 14 dic 2026 a Clarity (proyecto actuaria+) y Jira.
import datetime as dt, html, os, re

OUT = ".."
SLUG = "2026-12-14-semanal"

# ---------- datos (Clarity) ----------
PREV = [dt.date(2026,11,30) + dt.timedelta(d) for d in range(7)]
CUR  = [dt.date(2026,12,7)  + dt.timedelta(d) for d in range(7)]
ses  = dict(zip(PREV+CUR, [705,788,847,837,567,57,18, 345,837,1172,935,981,304,296]))
ren  = dict(zip(PREV+CUR, [370,335,379,311,188,15,10, 107,204,209,168,132,9,12]))
fb   = dict(zip(PREV+CUR, [0,0,0,0,0,0,0,              0,145,279,216,209,237,250]))

D = dict(ses_prev=3819, ses_cur=4870, usr_prev=1978, usr_cur=2801,
         ren_prev=1608, ren_cur=840, fb_cur=1335,
         tk_prev=16, tk_cur=21)
assert sum(ses[d] for d in PREV)==D["ses_prev"] and sum(ses[d] for d in CUR)==D["ses_cur"]
D["sin_ren_prev"] = D["ses_prev"]-D["ren_prev"]          # 2 211
D["sin_ren_cur"]  = D["ses_cur"]-D["ren_cur"]            # 4 030
D["sin_ren_sin_fb"] = D["sin_ren_cur"]-D["fb_cur"]       # 2 695

def n(x, dec=0):
    if dec: return f"{x:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", " ")
    return f"{round(x):,}".replace(",", " ")
def pct(a,b): return round((a/b-1)*100)
def share(a,b,dec=0): return n(a/b*100, dec)

NAVY, CORAL, LIGHT, INK, GRID = "#2b4c9b", "#e0733f", "#9fb3e0", "#16213e", "#e6e1d8"
DIAS = ["lun","mar","mié","jue","vie","sáb","dom"]

def daily_chart():
    days = PREV+CUR
    W,H,L,B,T = 1100, 300, 44, 40, 20
    pw=W-L-10; gap=24; bw=(pw-gap)/len(days); mx=1200
    y=lambda v: T+(H-T-B)*(1-v/mx)
    s=[f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Sesiones diarias en actuaria+ del 30 de noviembre al 13 de diciembre de 2026, separadas en enlaces de renovación, visitas desde Facebook y resto" class="chart">']
    for g in (0,400,800,1200):
        s.append(f'<line x1="{L}" x2="{W-10}" y1="{y(g):.1f}" y2="{y(g):.1f}" stroke="{GRID}"/><text x="{L-8}" y="{y(g)+4:.1f}" text-anchor="end" class="ax">{n(g)}</text>')
    for i,d in enumerate(days):
        x=L+i*bw+(gap if i>=7 else 0)+2; w=bw-4
        r, f = ren[d], fb[d]; rest = ses[d]-r-f
        base=0
        for v,col,lab in ((rest,NAVY,"resto"),(r,CORAL,"enlaces de renovación"),(f,LIGHT,"desde Facebook")):
            if v<=0: continue
            s.append(f'<rect x="{x:.1f}" y="{y(base+v):.1f}" width="{w:.1f}" height="{max(y(base)-y(base+v),1):.1f}" fill="{col}"><title>{d.day}/{d.month:02d}: {n(v)} sesiones · {lab}</title></rect>')
            base+=v
        s.append(f'<text x="{x+w/2:.1f}" y="{y(ses[d])-6:.1f}" text-anchor="middle" class="lbl{" strong" if d==dt.date(2026,12,9) else ""}">{n(ses[d])}</text>')
        s.append(f'<text x="{x+w/2:.1f}" y="{H-22}" text-anchor="middle" class="ax">{DIAS[d.weekday()]} {d.day}</text>')
    s.append(f'<text x="{L+3.5*bw:.1f}" y="{H-4}" text-anchor="middle" class="lbl">Semana anterior · 30 nov – 6 dic</text>')
    s.append(f'<text x="{L+gap+10.5*bw:.1f}" y="{H-4}" text-anchor="middle" class="lbl">Esta semana · 7 – 13 dic</text>')
    s.append('</svg>'); return "".join(s)

def paired_bars(rows, title, unit, a_lab="Semana anterior", b_lab="Esta semana"):
    mx=max(max(a,b) for _,a,b in rows)
    out=[f'<div class="pbars" role="img" aria-label="{html.escape(title)}">']
    for lab,a,b in rows:
        out.append(f'''<div class="pb-row"><div class="pb-lab">{lab}</div><div class="pb-bars">
<div class="pb oct" style="width:{a/mx*100:.1f}%" title="{a_lab}: {n(a)} {unit}"></div><span class="pb-v">{n(a)}</span>
<div class="pb nov" style="width:{b/mx*100:.1f}%" title="{b_lab}: {n(b)} {unit}"></div><span class="pb-v strong">{n(b)}</span></div></div>''')
    out.append('</div>'); return "".join(out)

# clics sin respuesta por página (misma consulta para las dos semanas)
dead_rows = [("Nuevo estudio · paso 3", 478, 882), ("Mis estudios", 359, 472), ("Inicio de sesión", 79, 291),
             ("Inicio del portal", 165, 240), ("Página principal", 45, 182), ("Onboarding · Jerarquía", 68, 157),
             ("Mi cuenta · Contactos", 27, 56)]
# tickets de soporte por tema (Jira PC, sin publicidad ni avisos automáticos)
tk_rows = [("Acceso y usuarios", 10, 12), ("Carga de datos y plantilla", 1, 5), ("Estudios: acceso y descarga", 1, 2),
           ("Cálculos y reglas de negocio", 2, 0), ("Pagos", 1, 0), ("Otros o sin detalle", 1, 2)]
assert sum(a for _,a,_ in tk_rows)==D["tk_prev"] and sum(b for _,_,b in tk_rows)==D["tk_cur"]

funnel=[("Llegaron desde Facebook",1335),("Siguieron a Inicio de sesión",10),("Abrieron Precios",5),("Abrieron Registro",1)]
def funnel_html():
    mx=funnel[0][1]; out=['<div class="funnel">']
    for lab,v in funnel:
        out.append(f'<div class="f-row"><div class="f-bar" style="width:{max(v/mx*100,7):.1f}%"><span>{n(v)}</span></div><div class="f-lab">{lab}</div></div>')
    out.append('</div>'); return "".join(out)

ctx = dict(
  DAILY=daily_chart(), FUNNEL=funnel_html(),
  DEAD=paired_bars(dead_rows,"Clics sin respuesta por página, semana anterior contra esta semana","clics sin respuesta"),
  TICKETS=paired_bars(tk_rows,"Tickets de soporte por tema, semana anterior contra esta semana","tickets"),
  SES=n(D["ses_cur"]), SES_PREV=n(D["ses_prev"]), SES_PCT=str(pct(D["ses_cur"],D["ses_prev"])),
  USR=n(D["usr_cur"]), USR_PREV=n(D["usr_prev"]), USR_PCT=str(pct(D["usr_cur"],D["usr_prev"])),
  SINREN=n(D["sin_ren_cur"]), SINREN_PREV=n(D["sin_ren_prev"]), SINREN_PCT=str(pct(D["sin_ren_cur"],D["sin_ren_prev"])),
  SINREN_SINFB=n(D["sin_ren_sin_fb"]), SINREN_SINFB_PCT=str(pct(D["sin_ren_sin_fb"],D["sin_ren_prev"])),
  TK=n(D["tk_cur"]), TK_PREV=n(D["tk_prev"]), TK_PCT=str(pct(D["tk_cur"],D["tk_prev"])),
  REN=n(D["ren_cur"]), REN_PREV=n(D["ren_prev"]), REN_PCT=str(-pct(D["ren_cur"],D["ren_prev"])),
  NEW_SHARE=share(2556,4870), NEW_SHARE_PREV=share(1846,3819),
  MOB_SHARE=share(1428,4870), MOB_PREV=share(149,3819),
  DEAD_SHARE=share(998,4870,1), DEAD_SHARE_PREV=share(792,3819,1),
  RAGE_SHARE=share(49,4870,1), RAGE_SHARE_PREV=share(26,3819,1),
  P3_SHARE=share(166,388), P3_SHARE_PREV=share(94,237),
  CON_SHARE=share(13,57), CON_SHARE_PREV=share(15,58),
  EST_SHARE=share(190,1052), EST_SHARE_PREV=share(126,850),
  JER_SHARE=share(31,91), JER_SHARE_PREV=share(22,64),
  LOGIN_SHARE=share(107,1896,1), LOGIN_SHARE_PREV=share(61,1544,1),
)

head = open("template.html", encoding="utf-8").read().split("<body>")[0]
head = re.sub(r"<title>.*?</title>", "<title>PULSO+ · Semana del 7 al 13 de diciembre de 2026 · El informe de los productos digitales de Actuaria</title>", head)
head = head.replace("</style>", """.chart .strong{font-weight:800}
.arch{list-style:none;padding:0;margin:18px 0 0;display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.arch li{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:16px 18px}
.arch a{font:800 19px/1.2 "Fraunces";text-decoration:none;color:var(--deep)} .arch span{display:block;font-size:14px;color:var(--muted);margin-top:4px}
.arch .now{border-color:var(--coral)}
.chg{display:block;font-size:13px;color:var(--muted);margin-top:4px}
@media (max-width:860px){.arch{grid-template-columns:1fr}}
</style>""")
body = open("template_semanal.html", encoding="utf-8").read()
for k,v in ctx.items(): body = body.replace("{{"+k+"}}", v)
left = re.findall(r"\{\{[A-Z_]+\}\}", body)
assert not left, left
page = head + body
# separador de miles que no se corta al final de línea (solo en texto, fuera de etiquetas)
page = re.sub(r">([^<]*)<", lambda m: ">"+re.sub(r"(\d) (\d{3})\b", "\\1\u00a0\\2", m.group(1))+"<", page)
open(f"{OUT}/ediciones/{SLUG}.html","w",encoding="utf-8").write(page.replace("{ROOT}","../").replace("{ED}",""))
open(f"{OUT}/index.html","w",encoding="utf-8").write(page.replace("{ROOT}","").replace("{ED}","ediciones/"))
print("ok", {k:ctx[k] for k in ctx if k not in ("DAILY","FUNNEL","DEAD","TICKETS")})
