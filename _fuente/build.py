# Genera PULSO+ (edición mensual de noviembre 2026) como sitio estático para GitHub Pages.
import datetime as dt, json, os, html

OUT = ".."
os.makedirs(f"{OUT}/img", exist_ok=True)
os.makedirs(f"{OUT}/ediciones", exist_ok=True)

HOL = {dt.date(2026,10,9), dt.date(2026,11,2), dt.date(2026,11,3), dt.date(2026,11,20)}

oct_daily = [60,79,13,5,113,84,81,98,25,8,10,90,102,87,156,105,20,5,147,127,165,141,110,20,4,170,99,107,131,98,17]
nov_daily = [10,12,21,158,252,197,42,12,297,273,303,226,262,12,3,312,348,266,250,21,9,3,294,265,694,899,609,55,33,705]
renov_daily = {1:1,2:5,3:5,4:54,5:74,6:58,7:19,8:7,9:72,10:66,11:79,12:58,13:51,14:1,15:0,16:89,17:71,18:48,19:45,20:4,21:1,22:2,23:57,24:54,25:402,26:612,27:367,28:26,29:15,30:370}
print("suma oct", sum(oct_daily))
print("suma nov", sum(nov_daily))

def bdays(m, n): return [d for d in range(1,n+1) if dt.date(2026,m,d).weekday()<5 and dt.date(2026,m,d) not in HOL]
oct_bd, nov_bd = bdays(10,31), bdays(11,30)
oct_bd_avg = sum(oct_daily[d-1] for d in oct_bd)/len(oct_bd)
nov_bd_avg = sum(nov_daily[d-1] for d in nov_bd)/len(nov_bd)

def n(x, dec=0):
    s = f"{x:,.{dec}f}".replace(",", " ").replace(".", ",") if dec else f"{round(x):,}".replace(",", " ")
    return s
def pct(a,b): return round((a/b-1)*100)

D = dict(
  ses_oct=2476, ses_nov=6843, usr_oct=1022, usr_nov=3168,
  sin_renov_nov=4131, sin_renov_oct=2474,
  renov_ses=2712, renov_usr=1784,
  f_confirmar=349, f_plan_actual=263, f_enterprise=42, f_medida=29, f_proforma=138,
  dead_oct=553, dead_nov=1441, rage_oct=24, rage_nov=54,
  cont_dead=698, cont_ses=311, cont_ses_dead=160,
  est_dead=457, est_dead_oct=170, est_ses=1426, est_ses_dead=254,
  pc=6617, mob=223, tab=3, new_nov=3508, new_oct=1141,
  inp_login_oct=437, inp_login_nov=570, inp_home_oct=367, inp_home_nov=483,
  rest_oct=72, rest_nov=184, tk_oct=23, tk_nov=51, tk_res_nov=45,
)
D["oct_bd_avg"], D["nov_bd_avg"] = oct_bd_avg, nov_bd_avg
json.dump(D, open("data/metricas_nov.json","w"), indent=1)

# ---------- gráficos SVG ----------
NAVY, CORAL, INK, MUTED, GRID = "#2b4c9b", "#e0733f", "#16213e", "#5b6275", "#e6e1d8"

def daily_chart():
    days = [(dt.date(2026,10,i+1), v) for i,v in enumerate(oct_daily)] + [(dt.date(2026,11,i+1), v) for i,v in enumerate(nov_daily)]
    W,H,L,B,T = 1100, 300, 44, 34, 16
    pw = W-L-10; bw = pw/len(days); mx = 900
    y = lambda v: T + (H-T-B)*(1-v/mx)
    s = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Sesiones diarias en Actuaria+, octubre y noviembre de 2026" class="chart">']
    for g in (0,300,600,900):
        s.append(f'<line x1="{L}" x2="{W-10}" y1="{y(g):.1f}" y2="{y(g):.1f}" stroke="{GRID}" stroke-width="1"/>'
                 f'<text x="{L-8}" y="{y(g)+4:.1f}" text-anchor="end" class="ax">{g}</text>')
    for i,(d,v) in enumerate(days):
        x = L + i*bw + 1
        weekend = d.weekday()>=5 or d in HOL
        col = NAVY if d.month==11 else CORAL
        op = 0.35 if weekend else 1
        h = max(y(0)-y(v), 1)
        lab = d.strftime("%d/%m")
        s.append(f'<rect x="{x:.1f}" y="{y(v):.1f}" width="{bw-2:.1f}" height="{h:.1f}" rx="2" fill="{col}" opacity="{op}"><title>{lab}: {v} sesiones{" · fin de semana o feriado" if weekend else ""}</title></rect>')
        if d.day in (1,15):
            s.append(f'<text x="{x+bw/2:.1f}" y="{H-12}" text-anchor="middle" class="ax">{d.day} {"oct" if d.month==10 else "nov"}</text>')
    # promedios por día laborable
    for m,avg,col in ((10,oct_bd_avg,CORAL),(11,nov_bd_avg,NAVY)):
        i0 = 0 if m==10 else 31; i1 = 31 if m==10 else 61
        x0, x1 = L+i0*bw, L+i1*bw
        s.append(f'<line x1="{x0:.1f}" x2="{x1:.1f}" y1="{y(avg):.1f}" y2="{y(avg):.1f}" stroke="{INK}" stroke-width="1.5" stroke-dasharray="4 4"/>')
        s.append(f'<text x="{x0+6:.1f}" y="{y(avg)-6:.1f}" class="lbl">Promedio por día laborable: {n(avg)}</text>')
    # pico
    i = 31+25; v = nov_daily[25]
    s.append(f'<text x="{L+i*bw+bw/2:.1f}" y="{y(v)-8:.1f}" text-anchor="middle" class="lbl strong">899 · 26 nov</text>')
    s.append('</svg>')
    return "".join(s)

def renov_chart():
    W,H,L,B,T = 1100, 240, 44, 30, 16
    pw=W-L-10; bw=pw/30; mx=700
    y=lambda v: T+(H-T-B)*(1-v/mx)
    s=[f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Sesiones diarias en los enlaces de renovación, noviembre de 2026" class="chart">']
    for g in (0,350,700):
        s.append(f'<line x1="{L}" x2="{W-10}" y1="{y(g):.1f}" y2="{y(g):.1f}" stroke="{GRID}"/><text x="{L-8}" y="{y(g)+4:.1f}" text-anchor="end" class="ax">{g}</text>')
    for d in range(1,31):
        v=renov_daily[d]; x=L+(d-1)*bw+1; dd=dt.date(2026,11,d)
        op=0.35 if (dd.weekday()>=5 or dd in HOL) else 1
        s.append(f'<rect x="{x:.1f}" y="{y(v):.1f}" width="{bw-2:.1f}" height="{max(y(0)-y(v),1):.1f}" rx="2" fill="{NAVY}" opacity="{op}"><title>{d} nov: {v} sesiones en enlaces de renovación</title></rect>')
        if d in (1,8,15,22,29): s.append(f'<text x="{x+bw/2:.1f}" y="{H-10}" text-anchor="middle" class="ax">{d} nov</text>')
    s.append(f'<text x="{L+25*bw+bw/2:.1f}" y="{y(612)-8:.1f}" text-anchor="middle" class="lbl strong">612 · 26 nov</text>')
    s.append('</svg>'); return "".join(s)

def paired_bars(rows, title, unit):
    # rows: (etiqueta, octubre, noviembre)
    mx = max(max(a or 0,b) for _,a,b in rows)
    out=[f'<div class="pbars" role="img" aria-label="{html.escape(title)}">']
    for lab,a,b in rows:
        wa = 0 if a is None else a/mx*100; wb=b/mx*100
        out.append(f'''<div class="pb-row"><div class="pb-lab">{lab}</div><div class="pb-bars">
<div class="pb oct" style="width:{wa:.1f}%" title="Octubre: {'menos de lo visible' if a is None else n(a)} {unit}"></div><span class="pb-v">{'—' if a is None else n(a)}</span>
<div class="pb nov" style="width:{wb:.1f}%" title="Noviembre: {n(b)} {unit}"></div><span class="pb-v strong">{n(b)}</span></div></div>''')
    out.append('</div>'); return "".join(out)

dead_rows = [("Mi cuenta · Contactos", None, 698), ("Mis estudios", 170, 457), ("Inicio del portal", 180, 320),
             ("Onboarding · Jerarquía", 116, 199), ("Inicio de sesión", 181, 188), ("Nuevo estudio", 250, 108)]
tk_rows = [("Acceso y usuarios", 15, 29), ("Carga de datos y plantilla", 1, 8), ("Estudios: acceso y descarga", 2, 7),
           ("Cálculos y reglas de negocio", 3, 5), ("Pagos", 0, 2)]

funnel = [("Abrieron un enlace de renovación", 2712, "sesiones"), ("Pulsaron «Confirmar renovación»", 349, "sesiones"),
          ("Confirmaron su plan actual", 263, "sesiones"), ("Abrieron la proforma", 138, "sesiones")]
def funnel_html():
    mx=funnel[0][1]; out=['<div class="funnel">']
    for lab,v,u in funnel:
        out.append(f'<div class="f-row"><div class="f-bar" style="width:{max(v/mx*100,6):.1f}%"><span>{n(v)}</span></div><div class="f-lab">{lab}</div></div>')
    out.append('</div>'); return "".join(out)

def img_slot(name, alt, prompt, ratio="16/9"):
    path=f"img/{name}"
    if os.path.exists(f"{OUT}/{path}"):
        return f'<img src="{{ROOT}}{path}" alt="{html.escape(alt)}" style="aspect-ratio:{ratio}" loading="lazy">'
    return f'<div class="img-slot" style="aspect-ratio:{ratio}" data-prompt="{html.escape(prompt)}"><span>Imagen en preparación · Gemini</span></div>'

top_pages = [("Inicio de sesión",2117,2897),("Inicio del portal",804,1731),("Mis estudios",589,1426),("Nuevo estudio",347,675),("Mi cuenta · Empresas",151,417)]

TPL = open("template.html", encoding="utf-8").read()
ctx = dict(
  DAILY=daily_chart(), RENOV=renov_chart(), FUNNEL=funnel_html(),
  DEAD=paired_bars(dead_rows,"Clics sin respuesta por página, octubre contra noviembre","clics sin respuesta"),
  TICKETS=paired_bars(tk_rows,"Tickets de soporte por tema, octubre contra noviembre","tickets"),
  IMG_COVER=img_slot("portada-noviembre.jpg","Ilustración editorial de un pulso digital que crece sobre un panel de control","cover"),
  IMG_RENOV=img_slot("renovacion.jpg","Ilustración de un calendario que pasa de 2026 a 2027 con una casilla marcada","renov","4/3"),
  IMG_SOPORTE=img_slot("soporte.jpg","Ilustración de una llave y un candado abiertos sobre una pantalla de inicio de sesión","soporte","4/3"),
  OCT_BD=n(oct_bd_avg), NOV_BD=n(nov_bd_avg),
)
for k,v in ctx.items(): TPL = TPL.replace("{{"+k+"}}", v)
open(f"{OUT}/ediciones/2026-11-mensual.html","w",encoding="utf-8").write(TPL.replace("{ROOT}","../"))
# index.html ahora lo genera la edición más reciente (ver build_semanal.py); no se sobrescribe aquí.
open(f"{OUT}/.nojekyll","w").write("")
open(f"{OUT}/robots.txt","w").write("User-agent: *\nDisallow: /\n")
print("ok", n(oct_bd_avg), n(nov_bd_avg))
