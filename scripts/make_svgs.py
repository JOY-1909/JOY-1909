#!/usr/bin/env python3
"""Generates the animated SVGs used by the profile README.

Run from the repo root:  python3 scripts/make_svgs.py
Writes assets/header.svg, terminal.svg, stack.svg, pipeline.svg, footer.svg.

GitHub shows README images through <img>, which allows CSS animation inside
an SVG but blocks scripts and external files. So every icon is embedded and
every animation is plain CSS, with a prefers-reduced-motion fallback.
"""
import base64, os, random, re, urllib.request
from xml.sax.saxutils import escape as esc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Ubuntu, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"
TEAL, BG, SLATE, LINE = "#38BDF8", "#020617", "#94A3B8", "#1E293B"
REDUCE = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"


def write(name, svg):
    with open(os.path.join(ASSETS, name), "w") as f:
        f.write(svg)
    print(f"wrote assets/{name}  {len(svg)//1024} KB")


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "profile-svg-generator"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode()


# ───────────────────────────── header ─────────────────────────────
def header():
    W, Hh, hz = 1200, 380, 268
    rnd = random.Random(1909)
    # 3D floor: horizontal lines travel from the horizon towards the viewer,
    # y = horizon + depth / z, sampled into keyframes so the motion is true perspective.
    stops = []
    for i in range(11):
        t = i / 10
        z = 10 - 9.4 * t
        stops.append(f"{t*100:.0f}%{{transform:translateY({hz + (Hh-hz)/z:.1f}px)}}")
    floor_kf = "@keyframes floor{" + "".join(stops) + "}"
    hlines = "".join(f'<line class="fl" style="animation-delay:-{k*0.5}s" x1="0" x2="{W}" y1="0" y2="0"/>' for k in range(8))
    vlines = "".join(f'<line x1="600" y1="{hz}" x2="{600+k*130}" y2="{Hh}"/>' for k in range(-16, 17))

    # constellation behind the name
    pts = [(rnd.randint(30, 1170), rnd.randint(24, 250)) for _ in range(34)]
    edges = []
    for i, (x1, y1) in enumerate(pts):
        for x2, y2 in pts[i+1:]:
            if (x1-x2)**2 + (y1-y2)**2 < 150**2:
                edges.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>')
    nodes = "".join(f'<circle class="tw" style="animation-delay:-{rnd.uniform(0,4):.2f}s" cx="{x}" cy="{y}" r="{rnd.choice([1.5,2,2.5])}"/>' for x, y in pts)
    parts = "".join(
        f'<circle class="pt" style="animation-duration:{rnd.uniform(6,11):.1f}s;animation-delay:-{rnd.uniform(0,10):.1f}s" '
        f'cx="{rnd.randint(20,1180)}" cy="{rnd.randint(300,380)}" r="{rnd.uniform(1,2.6):.1f}" fill="{rnd.choice([TEAL,"#38BDF8","#818CF8"])}"/>'
        for _ in range(26))
    words = ["infrastructure as code", "ci/cd pipelines that ship themselves", "observability &amp; alerting",
             "devsecops &amp; hardening", "linux · containers · cloud"]
    kw = "".join(f'<text class="kw" style="animation-delay:{i*3}s" x="600" y="238">▸ {w}</text>' for i, w in enumerate(words))
    name = "Joy Banerjee"
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {Hh}" width="{W}" height="{Hh}" role="img" aria-labelledby="t">
<title id="t">Joy Banerjee, Cloud &amp; DevOps Engineer at Euclideum Solutions</title>
<defs>
 <clipPath id="frame"><rect width="{W}" height="{Hh}" rx="18"/></clipPath>
 <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG}"/><stop offset="1" stop-color="#06122B"/></linearGradient>
 <linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity=".9"/></linearGradient>
 <mask id="floorMask"><rect y="{hz}" width="{W}" height="{Hh-hz}" fill="url(#fade)"/></mask>
 <linearGradient id="nameFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#BAE6FD"/></linearGradient>
 <linearGradient id="shineG" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
 <mask id="nameMask"><text x="600" y="142" class="nm" fill="#fff">{name}</text></mask>
 <filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="70"/></filter>
 <filter id="glow" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="8"/></filter>
</defs>
<style>
 .nm{{font:800 88px {SANS};letter-spacing:-1px;text-anchor:middle}}
 .sub{{font:500 25px {SANS};fill:#CBD5E1;text-anchor:middle;opacity:0;animation:up 1s 1.7s ease forwards}}
 .kw{{font:500 20px {MONO};fill:{TEAL};text-anchor:middle;opacity:0;animation:kw 15s infinite}}
 .chip{{font:500 14px {MONO};fill:{SLATE}}}
 .draw{{fill:none;stroke:{TEAL};stroke-width:1.4;stroke-dasharray:900;stroke-dashoffset:900;animation:draw 2.3s ease forwards}}
 .fill{{opacity:0;animation:fadein 1.1s 1.3s ease forwards}}
 .shine{{animation:shine 6s 2.6s ease-in-out infinite;transform:translateX(-300px)}}
 .fl{{stroke:{TEAL};stroke-width:1.2;animation:floor 4s linear infinite}}
 .grid line{{stroke:{TEAL};stroke-width:1}}
 .net line{{stroke:#38BDF8;stroke-opacity:.10}}
 .tw{{fill:#7DD3FC;animation:tw 4s ease-in-out infinite}}
 .pt{{animation:rise 8s linear infinite}}
 .b1{{animation:d1 14s ease-in-out infinite}} .b2{{animation:d2 18s ease-in-out infinite}} .b3{{animation:d3 16s ease-in-out infinite}}
 .dot{{fill:#38BDF8;animation:pulse 2s ease-in-out infinite;transform-box:fill-box;transform-origin:center}}
 {floor_kf}
 @keyframes draw{{to{{stroke-dashoffset:0}}}}
 @keyframes fadein{{to{{opacity:1}}}}
 @keyframes up{{from{{opacity:0;transform:translateY(10px)}}to{{opacity:1;transform:none}}}}
 @keyframes shine{{0%{{transform:translateX(-300px)}}45%,100%{{transform:translateX(1500px)}}}}
 @keyframes kw{{0%{{opacity:0;transform:translateY(10px)}}2%,17%{{opacity:1;transform:none}}20%,100%{{opacity:0;transform:translateY(-10px)}}}}
 @keyframes tw{{0%,100%{{opacity:.25}}50%{{opacity:.9}}}}
 @keyframes rise{{0%{{transform:translateY(0);opacity:0}}15%{{opacity:.9}}100%{{transform:translateY(-240px);opacity:0}}}}
 @keyframes d1{{0%,100%{{transform:translate(0,0)}}50%{{transform:translate(160px,40px)}}}}
 @keyframes d2{{0%,100%{{transform:translate(0,0)}}50%{{transform:translate(-180px,30px)}}}}
 @keyframes d3{{0%,100%{{transform:translate(0,0)}}50%{{transform:translate(80px,-40px)}}}}
 @keyframes pulse{{0%,100%{{transform:scale(1);opacity:1}}50%{{transform:scale(1.6);opacity:.5}}}}
 @media (prefers-reduced-motion: reduce){{*{{animation:none!important}}.fill,.sub{{opacity:1}}.kw:first-of-type{{opacity:1}}.fl{{display:none}}}}
</style>
<g clip-path="url(#frame)">
 <rect width="{W}" height="{Hh}" fill="url(#bg)"/>
 <g filter="url(#blur)" opacity=".42">
  <circle class="b1" cx="230" cy="70" r="190" fill="#1D4ED8"/>
  <circle class="b2" cx="990" cy="60" r="200" fill="#1E3A8A"/>
  <circle class="b3" cx="620" cy="300" r="170" fill="#0369A1"/>
 </g>
 <g class="net">{"".join(edges)}{nodes}</g>
 <ellipse cx="600" cy="{hz}" rx="480" ry="16" fill="{TEAL}" opacity=".22" filter="url(#glow)"/>
 <g mask="url(#floorMask)"><g class="grid">{vlines}</g>{hlines}</g>
 <line x1="0" x2="{W}" y1="{hz}" y2="{hz}" stroke="{TEAL}" stroke-opacity=".6"/>
 {parts}
 <text x="600" y="142" class="nm draw">{name}</text>
 <text x="600" y="142" class="nm fill" fill="url(#nameFill)">{name}</text>
 <g mask="url(#nameMask)"><rect class="shine" x="0" y="40" width="160" height="120" fill="url(#shineG)" transform="skewX(-20)"/></g>
 <text x="600" y="190" class="sub">Cloud &amp; DevOps Engineer  ·  Euclideum Solutions</text>
 {kw}
 <text x="28" y="36" class="chip">~/joy-1909</text>
</g>
<rect x=".5" y=".5" width="{W-1}" height="{Hh-1}" rx="18" fill="none" stroke="{LINE}"/>
</svg>'''
    write("header.svg", svg)


# ───────────────────────────── terminal ─────────────────────────────
def terminal():
    W, x0, y0, lh, fs = 1200, 40, 96, 31, 19
    cw = fs * 0.602  # monospace advance
    script = [
        ("cmd", "whoami"),
        ("out", "Joy Banerjee · Cloud & DevOps Engineer @ Euclideum Solutions"),
        ("cmd", "cat experience.log"),
        ("out", "[now ]  Cloud & DevOps Engineer   Euclideum Solutions"),
        ("out", "[past]  Research Intern           IISER Mohali"),
        ("out", "[2025]  Runners Up                Smart India Hackathon"),
        ("out", "[2027]  B.Tech, Computer Science Engineering (expected)"),
        ("cmd", "cat focus.txt"),
        ("out", "infrastructure as code · ci/cd · observability · security hardening"),
        ("cmd", "uptime"),
        ("out", "up since 2023, currently learning kubernetes"),
    ]
    prompt = "➜  ~ "
    t, y, body, css = 0.6, y0, [], []
    for i, (kind, text) in enumerate(script):
        cls = f"l{i}"
        css.append(f".{cls}{{animation:show .01s {t:.2f}s forwards}}")
        if kind == "cmd":
            n = len(text)
            dur = n * 0.06 + 0.05
            cx = x0 + len(prompt) * cw
            body.append(f'<g class="ln {cls}"><text x="{x0}" y="{y}"><tspan class="p">{esc(prompt)}</tspan><tspan class="c">{esc(text)}</tspan></text>'
                        f'<g class="cov" style="animation:type {dur:.2f}s steps({n}) {t:.2f}s forwards;--d:{n*cw:.1f}px">'
                        f'<rect x="{cx:.1f}" y="{y-fs}" width="{W}" height="{lh}" fill="#0B1220"/>'
                        f'<rect class="cur" style="animation-delay:{t+dur:.2f}s" x="{cx:.1f}" y="{y-fs+2}" width="{cw:.1f}" height="{fs+4}" fill="{TEAL}"/></g></g>')
            css.append(f".{cls} .cov{{--w:{n*cw:.1f}px}}")
            t += dur + 0.35
        else:
            body.append(f'<text class="ln o {cls}" x="{x0}" y="{y}">{esc(text)}</text>')
            t += 0.14
            if i + 1 < len(script) and script[i+1][0] == "cmd":
                t += 0.5
        y += lh
    # final prompt with blinking cursor
    last = f"l{len(script)}"
    css.append(f".{last}{{animation:show .01s {t:.2f}s forwards}}")
    body.append(f'<g class="ln {last}"><text x="{x0}" y="{y}"><tspan class="p">{esc(prompt)}</tspan></text>'
                f'<rect class="blink" x="{x0+len(prompt)*cw:.1f}" y="{y-fs+2}" width="{cw:.1f}" height="{fs+4}" fill="{TEAL}"/></g>')
    H = y + 34
    # each cover slides right by exactly the typed width; per-line keyframes keep it CSS-only
    type_kf = []
    for i, (kind, text) in enumerate(script):
        if kind == "cmd":
            type_kf.append(f".l{i} .cov{{animation-name:type{i}!important}}@keyframes type{i}{{to{{transform:translateX({len(text)*cw:.1f}px)}}}}")
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t">
<title id="t">Terminal: whoami, Cloud &amp; DevOps Engineer at Euclideum Solutions; previously Research Intern at IISER Mohali; Runners Up at Smart India Hackathon 2025; B.Tech CSE 2027.</title>
<style>
 text{{font:{fs}px {MONO};fill:#E2E8F0;white-space:pre}}
 .p{{fill:{TEAL};font-weight:700}} .o{{fill:{SLATE}}}
 .ln{{opacity:0}} .cur{{animation:hide .01s forwards}}
 .blink{{animation:blink 1s steps(1) infinite}}
 .ttl{{font:600 15px {SANS};fill:#64748B;text-anchor:middle}}
 @keyframes show{{to{{opacity:1}}}} @keyframes hide{{to{{opacity:0}}}}
 @keyframes blink{{50%{{opacity:0}}}}
 {"".join(css)}
 {"".join(type_kf)}
 @media (prefers-reduced-motion: reduce){{*{{animation:none!important}}.ln{{opacity:1}}.cov{{display:none}}}}
</style>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="#0B1220" stroke="{LINE}"/>
<path d="M14.5 .5H{W-14.5}A14 14 0 0 1 {W-.5} 14.5V46H.5V14.5A14 14 0 0 1 14.5 .5Z" fill="#0F172A"/>
<line x1=".5" x2="{W-.5}" y1="46" y2="46" stroke="{LINE}"/>
<circle cx="26" cy="23" r="7" fill="#FF5F57"/><circle cx="50" cy="23" r="7" fill="#FEBC2E"/><circle cx="74" cy="23" r="7" fill="#28C840"/>
<text x="600" y="28" class="ttl">joy@devbox: ~ — zsh</text>
{"".join(body)}
</svg>'''
    write("terminal.svg", svg)


# ───────────────────────────── tech stack ─────────────────────────────
SI_HEX = {"hetzner": "D50C2D", "caddy": "1F88C0", "traefikproxy": "24A1C1", "mariadb": "C0765A", "frappe": "0089FF",
          "trivy": "6E8BFF", "owasp": "FFFFFF", "claude": "D97757", "ollama": "FFFFFF", "pandas": "E70488",
          "streamlit": "FF4B4B", "letsencrypt": "FFFFFF", "wireguard": "88171A"}
_cache = {}


def tile(kind, key, accent):
    """Returns an inner SVG (viewBox 256) for an icon tile."""
    if (kind, key) in _cache:
        return _cache[(kind, key)]
    out = None
    if kind == "sk":
        s = fetch(f"https://skillicons.dev/icons?i={key}")
        if len(s) > 300:
            out = '<image width="256" height="256" href="data:image/svg+xml;base64,' + base64.b64encode(s.encode()).decode() + '"/>'
    elif kind == "file":
        s = open(os.path.join(ASSETS, key)).read()
        out = '<image width="256" height="256" href="data:image/svg+xml;base64,' + base64.b64encode(s.encode()).decode() + '"/>'
    elif kind == "si":
        try:
            s = fetch(f"https://cdn.jsdelivr.net/npm/simple-icons@latest/icons/{key}.svg")
            d = re.search(r'<path d="([^"]+)"', s).group(1)
            out = (f'<rect width="256" height="256" rx="60" fill="#242938"/>'
                   f'<path transform="translate(56 56) scale(6)" fill="#{SI_HEX.get(key, "FFFFFF")}" d="{d}"/>')
        except Exception:
            out = None
    if out is None:  # monogram fallback
        out = (f'<rect width="256" height="256" rx="60" fill="#242938"/>'
               f'<text x="128" y="160" text-anchor="middle" style="font:800 92px {SANS};fill:{accent}">{esc(key)}</text>')
    _cache[(kind, key)] = out
    return out


def stack():
    cards = [
        ("01", "DevOps &amp; Automation", TEAL, [("sk", "docker", "Docker"), ("sk", "ansible", "Ansible"), ("sk", "githubactions", "Actions"),
            ("sk", "terraform", "Terraform"), ("sk", "linux", "Linux"), ("sk", "bash", "Bash"), ("sk", "git", "Git"), ("sk", "kubernetes", "K8s")]),
        ("02", "Cloud &amp; Edge", "#38BDF8", [("file", "oracle.svg", "OCI"), ("sk", "aws", "AWS"), ("sk", "gcp", "GCP"), ("sk", "cloudflare", "Cloudflare"),
            ("si", "hetzner", "Hetzner"), ("sk", "nginx", "Nginx"), ("si", "caddy", "Caddy"), ("si", "traefikproxy", "Traefik")]),
        ("03", "Observability &amp; Security", "#818CF8", [("sk", "grafana", "Grafana"), ("sk", "prometheus", "Prometheus"), ("mono", "Lk", "Loki"),
            ("sk", "sentry", "Sentry"), ("si", "trivy", "Trivy"), ("mono", "Sg", "Semgrep"), ("mono", "Gl", "Gitleaks"), ("si", "owasp", "OWASP ZAP")]),
        ("04", "Backend &amp; Data", "#0EA5E9", [("sk", "python", "Python"), ("sk", "fastapi", "FastAPI"), ("sk", "flask", "Flask"), ("si", "frappe", "Frappe"),
            ("sk", "redis", "Redis"), ("sk", "postgres", "Postgres"), ("si", "mariadb", "MariaDB"), ("sk", "mongodb", "MongoDB")]),
        ("05", "Frontend &amp; Testing", "#93C5FD", [("sk", "ts", "TypeScript"), ("sk", "js", "JavaScript"), ("sk", "vue", "Vue"), ("sk", "react", "React"),
            ("sk", "nextjs", "Next.js"), ("sk", "vite", "Vite"), ("sk", "tailwind", "Tailwind"), ("sk", "vitest", "Vitest")]),
        ("06", "ML &amp; AI", "#2563EB", [("sk", "pytorch", "PyTorch"), ("sk", "tensorflow", "TensorFlow"), ("sk", "sklearn", "scikit-learn"), ("sk", "opencv", "OpenCV"),
            ("si", "pandas", "pandas"), ("si", "streamlit", "Streamlit"), ("si", "claude", "Claude"), ("si", "ollama", "Ollama")]),
    ]
    W, gap, cw_, ch = 1000, 20, 320, 272
    ts, pitch = 54, 74
    padx = (cw_ - (4 * pitch - (pitch - ts))) / 2
    body, n = [], 0
    for ci, (num, title, acc, items) in enumerate(cards):
        cx, cy = (ci % 3) * (cw_ + gap), (ci // 3) * (ch + gap)
        g = [f'<g transform="translate({cx} {cy})">',
             f'<rect x=".5" y=".5" width="{cw_-1}" height="{ch-1}" rx="18" fill="url(#card)" stroke="{LINE}"/>',
             f'<circle cx="{cw_-30}" cy="26" r="90" fill="{acc}" opacity=".10" filter="url(#soft)"/>',
             f'<rect class="run" style="stroke:{acc};animation-delay:-{ci*1.1:.1f}s" x="1" y="1" width="{cw_-2}" height="{ch-2}" rx="17" pathLength="100"/>',
             f'<text x="22" y="42" class="num" fill="{acc}">{num}</text>',
             f'<text x="54" y="42" class="ttl">{title}</text>',
             f'<rect x="22" y="56" width="36" height="3" rx="1.5" fill="{acc}"/>']
        for j, (kind, key, label) in enumerate(items):
            tx, ty = padx + (j % 4) * pitch, 78 + (j // 4) * 94
            inner = tile(kind if kind != "mono" else "mono", key, acc)
            g.append(f'<g class="ic" style="animation-delay:{0.25 + ci*0.18 + j*0.07:.2f}s">'
                     f'<svg x="{tx:.1f}" y="{ty}" width="{ts}" height="{ts}" viewBox="0 0 256 256">{inner}</svg>'
                     f'<text x="{tx+ts/2:.1f}" y="{ty+ts+19}" class="lb">{label}</text></g>')
            n += 1
        g.append("</g>")
        body.append("".join(g))
    H = 2 * ch + gap
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t">
<title id="t">Tech stack: DevOps and automation, cloud and edge, observability and security, backend and data, frontend and testing, ML and AI</title>
<defs>
 <linearGradient id="card" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0F172A"/><stop offset="1" stop-color="{BG}"/></linearGradient>
 <filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="40"/></filter>
</defs>
<style>
 .num{{font:700 15px {MONO}}} .ttl{{font:700 20px {SANS};fill:#F1F5F9}}
 .lb{{font:500 13px {SANS};fill:{SLATE};text-anchor:middle}}
 .run{{fill:none;stroke-width:2;stroke-linecap:round;stroke-dasharray:14 86;animation:run 7s linear infinite}}
 .ic{{opacity:0;animation:pop .6s cubic-bezier(.2,.9,.3,1.3) forwards}}
 @keyframes run{{to{{stroke-dashoffset:-100}}}}
 @keyframes pop{{from{{opacity:0;transform:translateY(14px)}}to{{opacity:1;transform:none}}}}
 @media (prefers-reduced-motion: reduce){{*{{animation:none!important}}.ic{{opacity:1}}}}
</style>
{"".join(body)}
</svg>'''
    write("stack.svg", svg)


# ───────────────────────────── pipeline (isometric 3D) ─────────────────────────────
def pipeline():
    W, H, cy, s, fy = 1200, 330, 112, 44, 192
    stages = [("Commit", "Git|conventional commits"), ("Build", "Docker|GHCR"), ("Test", "Vitest|Playwright"),
              ("Scan", "Trivy|Semgrep|Gitleaks"), ("Deploy", "Ansible|GitHub Actions"), ("Observe", "Grafana|Prometheus|Loki")]
    xs = [140 + i * 184 for i in range(6)]
    T, travel = 6.6, 0.83
    k = 0.866 * s
    body = []
    for i, (cx, (name, tools)) in enumerate(zip(xs, stages)):
        top = f"{cx},{cy-s} {cx+k:.1f},{cy-s/2} {cx},{cy} {cx-k:.1f},{cy-s/2}"
        left = f"{cx-k:.1f},{cy-s/2} {cx},{cy} {cx},{cy+s} {cx-k:.1f},{cy+s/2}"
        right = f"{cx},{cy} {cx+k:.1f},{cy-s/2} {cx+k:.1f},{cy+s/2} {cx},{cy+s}"
        hit = i * travel * T / 5
        body.append(f'''<ellipse class="sh" style="animation-delay:-{i*0.3:.1f}s" cx="{cx}" cy="{fy}" rx="46" ry="9"/>
<g class="bob" style="animation-delay:-{i*0.3:.1f}s">
 <polygon points="{left}" fill="#1D4ED8"/><polygon points="{right}" fill="#1E3A8A"/><polygon points="{top}" fill="#60A5FA"/>
 <polygon class="hl" style="animation-delay:{hit:.2f}s" points="{top}" fill="#fff"/>
 <polyline points="{cx-k:.1f},{cy-s/2} {cx},{cy} {cx+k:.1f},{cy-s/2}" fill="none" stroke="#BAE6FD" stroke-opacity=".5"/>
 <text x="{cx}" y="{cy-s-16}" class="n">0{i+1}</text>
</g>
<text x="{cx}" y="236" class="st">{name}</text>{"".join(f'<text x="{cx}" y="{262+j*21}" class="tl">{t}</text>' for j, t in enumerate(tools.split("|")))}''')
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t">
<title id="t">How I ship: commit, build, test, scan, deploy, observe</title>
<defs><filter id="g" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="5"/></filter></defs>
<style>
 .st{{font:700 20px {SANS};fill:#F1F5F9;text-anchor:middle}} .tl{{font:13px {MONO};fill:{SLATE};text-anchor:middle}}
 .n{{font:700 13px {MONO};fill:{TEAL};text-anchor:middle}}
 .bob{{animation:bob 3s ease-in-out infinite}} .sh{{fill:#000;opacity:.55;animation:sh 3s ease-in-out infinite;transform-box:fill-box;transform-origin:center}}
 .hl{{opacity:0;animation:hl {T}s ease-out infinite}}
 .flow{{stroke:{TEAL};stroke-width:2;stroke-dasharray:6 10;animation:flow 1s linear infinite}}
 .pk{{animation:pk {T}s linear infinite}}
 @keyframes bob{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-10px)}}}}
 @keyframes sh{{0%,100%{{transform:scale(1)}}50%{{transform:scale(.8)}}}}
 @keyframes hl{{0%{{opacity:0}}3%{{opacity:.65}}16%,100%{{opacity:0}}}}
 @keyframes flow{{to{{stroke-dashoffset:-16}}}}
 @keyframes pk{{0%{{transform:translateX(0);opacity:0}}3%{{opacity:1}}{travel*100:.0f}%{{transform:translateX({xs[-1]-xs[0]}px);opacity:1}}90%,100%{{transform:translateX({xs[-1]-xs[0]}px);opacity:0}}}}
 {REDUCE}
</style>
<line x1="{xs[0]}" x2="{xs[-1]}" y1="{fy}" y2="{fy}" stroke="{LINE}" stroke-width="2"/>
<line class="flow" x1="{xs[0]}" x2="{xs[-1]}" y1="{fy}" y2="{fy}"/>
{"".join(body)}
<g class="pk"><circle cx="{xs[0]}" cy="{fy}" r="9" fill="{TEAL}" filter="url(#g)"/><circle cx="{xs[0]}" cy="{fy}" r="4.5" fill="#fff"/></g>
</svg>'''
    write("pipeline.svg", svg)


# ───────────────────────────── footer ─────────────────────────────
def footer():
    W, H = 1200, 170

    def wave(amp, base, phase):
        pts = []
        for x in range(0, 2 * W + 1, 20):
            import math
            pts.append(f"{x},{base + amp*math.sin(2*math.pi*x/W*2 + phase):.1f}")
        return f"M0,{H} L" + " L".join(pts) + f" L{2*W},{H} Z"
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t">
<title id="t">Thanks for visiting</title>
<defs><linearGradient id="w" x1="0" x2="1"><stop offset="0" stop-color="{TEAL}"/><stop offset=".5" stop-color="#0369A1"/><stop offset="1" stop-color="#1E3A8A"/></linearGradient></defs>
<style>
 .a{{animation:m 16s linear infinite}} .b{{animation:m 11s linear infinite reverse}} .c{{animation:m 22s linear infinite}}
 .tx{{font:500 16px {MONO};fill:{SLATE};text-anchor:middle}}
 @keyframes m{{to{{transform:translateX(-{W}px)}}}}
 {REDUCE}
</style>
<text x="600" y="44" class="tx">thanks for stopping by · keep shipping ✦</text>
<path class="c" d="{wave(10, 104, 0)}" fill="url(#w)" opacity=".25"/>
<path class="a" d="{wave(14, 118, 1.3)}" fill="url(#w)" opacity=".45"/>
<path class="b" d="{wave(9, 136, 2.6)}" fill="url(#w)" opacity=".8"/>
</svg>'''
    write("footer.svg", svg)


if __name__ == "__main__":
    header(); terminal(); stack(); pipeline(); footer()
