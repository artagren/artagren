import datetime, json, os, urllib.request
from xml.sax.saxutils import escape


ESTILO = "mixto"  # En estilo de la terminal se puede seleccionar para que se parezca a "macos", "debian" o "mixto" --> El mixto incluye una venta CLI estilo macOS con el texto CLI de Debian.
USUARIO = os.environ.get("GITHUB_REPOSITORY_OWNER", "usuario")
HOST = "debian"

FETCH = [  # Aquí se incluyen todos los datos que va a aprecer en el "neofetch"
    ("OS", "Debian GNU/Linux"),
    ("Host", "Mac"),
    ("Shell", "bash"),
]

LOGO = r'''
                                  _,met$$$$$gg.
                               ,g$$$$$$$$$$$$$$$P.
                             ,g$$P""       """Y$$.".
                            ,$$P'              `$$$. 
                          ',$$P       ,ggs.     `$$b:
                          `d$$'     ,$P"'   .    $$$
                           $$P      d$'     ,    $$P
                           $$:      $$.   -    ,d$$'
                           $$;      Y$b._   _,d$P'
                           Y$$.    `.`"Y$$$$P"' 
                           `$$b      "-.__
                            `Y$$b
                             `Y$$.
                               `$$b.
                                 `Y$$b.
                                   `"Y$b._
                                       `""""

                       _,           _,      ,'`.
                     `$$'         `$$'     `.  ,'
                      $$           $$        `'
                      $$           $$         _,           _ 
                ,d$$$g$$  ,d$$$b.  $$,d$$$b.`$$' g$$$$$b.`$$,d$$b.
               ,$P'  `$$ ,$P' `Y$. $$$'  `$$ $$  "'   `$$ $$$' `$$
               $$'    $$ $$'   `$$ $$'    $$ $$  ,ggggg$$ $$'   $$
               $$     $$ $$ggggg$$ $$     $$ $$ ,$P"   $$ $$    $$
               $$    ,$$ $$.       $$    ,$P $$ $$'   ,$$ $$    $$
               `$g. ,$$$ `$$._ _., $$ _,g$P' $$ `$b. ,$$$ $$    $$
                `Y$$P'$$. `Y$$$$P',$$$$P"'  ,$$. `Y$$P'$$.$$.  ,$$.
'''.strip("\n").splitlines()

COMANDOS = [  # A la izquierda se escribe el comando a ejecutar. Tras una coma se introduce que saldrá del comando.
    ("whoami", f"{USUARIO}: Junior developer · Unix enthusiast"),
    ("cat ~/.education", "Multiplatform App Development (DAM) Student · Spain"),
    ("cat ~/.stack", "Java, HTML, SQL, Python"),
    
]
SEGUNDOS_POR_LETRA = 0.12

def plural(n, uno, varios):
    return f"{n} {uno if n == 1 else varios}"

def years_on_github():
    try:
        req = urllib.request.Request(
            f"https://api.github.com/users/{USUARIO}",
            headers={"User-Agent": "profile"},
        )
        if os.environ.get("STATS_TOKEN"):
            req.add_header("Authorization", "Bearer " + os.environ["STATS_TOKEN"])
        with urllib.request.urlopen(req, timeout=15) as r:
            alta = json.load(r)["created_at"][:10]
        hoy, inicio = datetime.date.today(), datetime.date.fromisoformat(alta)
        total = (hoy.year - inicio.year) * 12 + hoy.month - inicio.month - (hoy.day < inicio.day)
        years, meses = divmod(total, 12)
        y, m = divmod(inicio.year * 12 + inicio.month - 1 + total, 12)
        ultimo_dia = (datetime.date(y + (m + 1) // 12, (m + 1) % 12 + 1, 1) - datetime.timedelta(days=1)).day
        dias = (hoy - datetime.date(y, m + 1, min(inicio.day, ultimo_dia))).days
        return ", ".join([plural(years, "año", "años"),
                          plural(meses, "mes", "meses"),
                          plural(dias, "día", "días")])
    except Exception:
        return None

uptime = years_on_github()
if uptime and not any(k == "Time on GitHub" for k, _ in FETCH):
    FETCH.append(("Time on GitHub", uptime))

mac = ESTILO == "macos"
FONDO = "#1e1e1e" if ESTILO != "debian" else "#0c0c0c"
BARRA = "#323233" if ESTILO != "debian" else "#2b2b2b"
VERDE, AZUL, GRIS, BLANCO, TEXTO, ROJO = "#8ae234", "#729fcf", "#9a9a9a", "#ffffff", "#d3d7cf", "#ef2955"
if mac:
    PROMPT = [(f"{USUARIO}@MacBook ~ % ", BLANCO)]
else:
    PROMPT = [(f"{USUARIO}@{HOST}", VERDE), (":", TEXTO), ("~", AZUL), ("$ ", TEXTO)]

LOGO_ANCHO = max((len(linea) for linea in LOGO), default=0)
CW, LH, PAD, TOP = 8.4, 20, 24, 66
W = max(962, int(PAD * 2 + (LOGO_ANCHO + 36) * CW))
FONT = 'font-family="SFMono-Regular,Menlo,DejaVu Sans Mono,Consolas,monospace"'
PW = sum(len(s) for s, _ in PROMPT) * CW
info = len(FETCH) + 4
filas = 1 + max(len(LOGO), info) + 1 + len(COMANDOS) * 2 + 1
H = TOP + filas * LH

svg = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
    f'<clipPath id="w"><rect width="{W}" height="{H}" rx="12"/></clipPath>',
    f'<g clip-path="url(#w)"><rect width="{W}" height="{H}" fill="{FONDO}"/><rect width="{W}" height="36" fill="{BARRA}"/></g>',
]
if ESTILO == "debian":  # botones a la derecha
    for i, s in enumerate("–□×"):
        svg.append(f'<text x="{W-70+i*24}" y="24" {FONT} font-size="16" fill="{TEXTO}">{s}</text>')
else:  # semáforo de macOS
    for i, c in enumerate(("#ff5f57", "#febc2e", "#28c840")):
        svg.append(f'<circle cx="{20+i*20}" cy="18" r="6" fill="{c}"/>')
titulo = f"{USUARIO} — -zsh" if mac else f"{USUARIO}@{HOST}: ~"
svg.append(f'<text x="{W/2}" y="23" text-anchor="middle" {FONT} font-size="13" fill="{GRIS}">{escape(titulo)}</text>')

def aparecer(t):
    return f'<set attributeName="opacity" to="1" begin="{t:.2f}s" fill="freeze"/>'

def texto(x, y, s, color, t=None, extra="", ajustar=True):
    oculto, anim = ('opacity="0"', aparecer(t)) if t is not None else ("", "")
    longitud = f' textLength="{len(s)*CW:.1f}" lengthAdjust="spacingAndGlyphs"' if ajustar else ""
    svg.append(
        f'<text x="{x:.1f}" y="{y}" xml:space="preserve" {FONT} font-size="14" fill="{color}"{longitud} {oculto} {extra}>'
        f'{anim}{escape(s)}</text>'
    )

def prompt(y, t):
    x = PAD
    for s, color in PROMPT:
        texto(x, y, s, color, t)
        x += len(s) * CW

def escribir(y, cmd, t, ident):
    dur = len(cmd) * SEGUNDOS_POR_LETRA
    x = PAD + PW
    svg.append(
        f'<clipPath id="{ident}"><rect x="{x:.1f}" y="{y-18}" width="0" height="26">'
        f'<animate attributeName="width" from="0" to="{len(cmd)*CW+12:.1f}" begin="{t:.2f}s" dur="{dur:.2f}s" fill="freeze"/></rect></clipPath>'
    )
    texto(x, y, cmd, BLANCO, extra=f'clip-path="url(#{ident})"')
    return t + dur + 0.35

t, y = 0.5, TOP
prompt(y, t)
t = escribir(y, "neofetch", t, "nf")
y += LH
x = PAD + (LOGO_ANCHO + 3) * CW
for i, linea in enumerate(LOGO):
    texto(PAD, y + i * LH, linea, ROJO, t + i * 0.04, ajustar=False)
cabecera = f"{USUARIO}@{HOST}"
texto(x, y, cabecera, VERDE, t, 'font-weight="700"')
texto(x, y + LH, "-" * len(cabecera), TEXTO, t + 0.06)
for i, (clave, valor) in enumerate(FETCH):
    cuando = t + (i + 2) * 0.08
    fila = y + (i + 2) * LH
    texto(x, fila, clave + ":", ROJO, cuando, 'font-weight="700"')
    texto(x + (len(clave) + 2) * CW, fila, valor, TEXTO, cuando)
t += len(FETCH) * 0.08 + 0.5
colores = ["#2e3436", "#cc0000", "#4e9a06", "#c4a000", "#3465a4", "#75507b", "#06989a", "#d3d7cf"]
for i, c in enumerate(colores):
    svg.append(
        f'<rect x="{x+i*26:.1f}" y="{y+(len(FETCH)+3)*LH-15}" width="26" height="18" fill="{c}" opacity="0">{aparecer(t)}</rect>'
    )
y += (max(len(LOGO), info) + 1) * LH

for i, (cmd, salida) in enumerate(COMANDOS):
    prompt(y, t)
    t = escribir(y, cmd, t, f"c{i}")
    y += LH
    texto(PAD, y, salida, TEXTO, t)
    t += 0.6
    y += LH
prompt(y, t)
svg.append(
    f'<rect x="{PAD+PW:.1f}" y="{y-14}" width="9" height="18" fill="{TEXTO}" opacity="0">'
    f'<animate attributeName="opacity" values="1;0;1" dur="1.1s" begin="{t:.2f}s" repeatCount="indefinite"/></rect></svg>'
)

os.makedirs("assets", exist_ok=True)
with open("assets/terminal.svg", "w", encoding="utf-8") as f:
    f.write("\n".join(svg))