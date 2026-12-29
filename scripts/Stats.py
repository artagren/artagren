import datetime, json, os, re, sys, urllib.error, urllib.parse, urllib.request

TOKEN = os.environ.get("STATS_TOKEN")
USER = os.environ.get("GITHUB_REPOSITORY_OWNER")
if not TOKEN or not USER:
    sys.exit("Falta STATS_TOKEN (créalo en Settings > Secrets and variables > Actions) o el usuario.")

# Colores para los distintos lenguajes de programación y lenguajes de marcas
COLORES = {"Python": "#3572A5", "JavaScript": "#f1e05a", "HTML": "#28293E", 
           "CSS": "#096C58", "Shell": "#89e051", "Java": "#cc1515", "Batchfile": "#3f4f3c",
           "Pascal": "#1d4ed8", "PHP": "#4F5D95", "SQL": "#00758f", 
           "Kotlin": "#5713D6", "Swift": "#AF6509", "Cobol": "#3b2f63"}

# Logotipos de distintos lenguajes de programación y lenguajes de marcas
LOGOS = {"Python": ("python", "white"), "JavaScript": ("javascript", "black"), "HTML": ("html5", "white"), 
         "CSS": ("css", "white"), "Shell": ("gnubash", "black"), "Java": ("openjdk", "white"), "PHP": ("php", "white"), 
         "Kotlin": ("kotlin", "white"), "Swift": ("swift", "white")}

def api(path):
    req = urllib.request.Request("https://api.github.com" + path, headers={
        "Accept": "application/vnd.github+json", "User-Agent": "profile-stats",
        "Authorization": "Bearer " + TOKEN})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"La API de GitHub respondió {e.code}. Revisa el token y sus permisos.")

repos, page = [], 1
while True:
    part = api(f"/user/repos?affiliation=owner&per_page=100&page={page}")
    repos += part
    if len(part) < 100:
        break
    page += 1
repos = [r for r in repos if r["owner"]["login"].lower() == USER.lower()]

langs = {}
for r in repos:
    if not r["fork"]:
        for name, n in api(f"/repos/{r['full_name']}/languages").items():
            langs[name] = langs.get(name, 0) + n

total = sum(langs.values()) or 1
orden = sorted(langs.items(), key=lambda kv: -kv[1])
shown = orden[:6]
rest = sum(n for _, n in orden[6:])
if rest:
    shown.append(("Other", rest))

cifras = [("repositorios", len(repos)),
          ("privados", sum(r["private"] for r in repos)),
          ("forks", sum(r["fork"] for r in repos)),
          ("estrellas", sum(r["stargazers_count"] for r in repos)),
          ("seguidores", api(f"/users/{USER}")["followers"])]

FONT = 'font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"'
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="760" height="230" viewBox="0 0 760 230">',
       '<defs><clipPath id="bar"><rect x="28" y="118" width="704" height="14" rx="7"/></clipPath></defs>',
       '<rect x="1" y="1" width="758" height="228" rx="14" fill="#0d1117" stroke="#30363d"/>']

def texto(x, y, s, size, color, extra=""):
    svg.append(f'<text x="{x}" y="{y}" {FONT} font-size="{size}" fill="{color}" {extra}>{s}</text>')

for i, (label, value) in enumerate(cifras):
    texto(28 + i * 143, 62, value, 38, "#e6edf3",)
    texto(28 + i * 143, 86, label, 14, "#8b949e")
x = 28
for i, (name, n) in enumerate(shown):
    color = COLORES.get(name, "#8b949e")
    w = 704 * n / total
    svg.append(f'<rect x="{x:.1f}" y="118" width="{w:.1f}" height="14" fill="{color}" clip-path="url(#bar)"/>')
    x += w
    cx, cy = 28 + (i % 4) * 178, 166 + (i // 4) * 26
    svg.append(f'<circle cx="{cx+6}" cy="{cy-5}" r="6" fill="{color}"/>')
    texto(cx + 18, cy, f"{name} {100*n/total:.1f}%", 13, "#c9d1d9")
hoy = datetime.date.today().isoformat()
texto(28, 218, f"repositorios públicos y privados · actualizado {hoy}", 11, "#6e7681")
svg.append("</svg>")
os.makedirs("assets", exist_ok=True)
with open("assets/stats.svg", "w", encoding="utf-8") as f:
    f.write("\n".join(svg))

def badge(alt, mensaje, color, logo=None, logo_color="white"):
    url = f"https://img.shields.io/badge/{mensaje}-{color}?style=flat"
    if logo:
        url += f"&logo={logo}&logoColor={logo_color}"
    return f'<img alt="{alt}" src="{url}">'

badges = []
for name, n in orden[:8]:
    label = urllib.parse.quote(name.replace("-", "--").replace("_", "__"), safe="")
    color = COLORES.get(name, "#8b949e").lstrip("#")
    badges.append(badge(name, f"{label}-{100*n/total:.1f}%25", color, *LOGOS.get(name, ())))

with open("README.md", encoding="utf-8") as f:
    md = f.read()
md = re.sub(r"(<!-- stack:start -->).*?(<!-- stack:end -->)",
            lambda m: m[1] + "\n" + " ".join(badges) + "\n" + m[2], md, flags=re.S)
# La fecha en la URL evita que se vea una imagen antigua en caché
md = re.sub(r"(assets/(?:stats|terminal)\.svg)(\?v=[\w-]*)?", lambda m: f"{m[1]}?v={hoy}", md)
with open("README.md", "w", encoding="utf-8") as f:
    f.write(md)
print("Estadísticas actualizadas.")