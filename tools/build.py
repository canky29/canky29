"""Profil görsellerini üretir.

Tüm SVG'ler (banner, bölüm başlıkları, süreç, araçlar, istatistik, proje
kartları, alt bilgi) bu dosyadan üretilir. Proje eklemek/düzenlemek için
tools/projeler.json dosyasını değiştirip şunu çalıştırın:

    python3 tools/build.py

README'deki PROJELER bölümü otomatik güncellenir.
"""
import json, os, re, textwrap
from xml.sax.saxutils import escape as e

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
FONT = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
MONO = "'JetBrains Mono', 'SF Mono', Consolas, 'Liberation Mono', Menlo, monospace"
BG0, BG1 = "#0b0f17", "#111827"
INK, MUTED, DIM, LINE = "#f0f6fc", "#9ba7b4", "#6e7681", "#263041"
BLUE, VIOLET, PINK, GREEN = "#60a5fa", "#a78bfa", "#f472b6", "#34d399"


def write(name, svg):
    open(os.path.join(ASSETS, name), "w", encoding="utf-8").write(svg)


def wrap(text, width):
    return textwrap.wrap(text, width=width)


def card_defs(uid, c, w, h, r=20):
    """Cam efektli kart: koyu degrade zemin + renkli degrade kenar + parıltı."""
    return f'''
    <linearGradient id="bg{uid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#141b26"/><stop offset="1" stop-color="{BG0}"/></linearGradient>
    <linearGradient id="bd{uid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c}" stop-opacity=".9"/><stop offset=".35" stop-color="{c}" stop-opacity=".15"/><stop offset="1" stop-color="{LINE}" stop-opacity=".6"/></linearGradient>
    <radialGradient id="gl{uid}"><stop offset="0" stop-color="{c}" stop-opacity=".28"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>
    <linearGradient id="sh{uid}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{c}" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="{c}" stop-opacity="0"/>
      <animateTransform attributeName="gradientTransform" type="translate" values="-1 0;1.2 0" dur="6s" repeatCount="indefinite"/>
    </linearGradient>
    <clipPath id="cl{uid}"><rect width="{w}" height="{h}" rx="{r}"/></clipPath>'''


def card_body(uid, w, h, r=20, glow=(90, 40, 260)):
    gx, gy, gr = glow
    return f'''
  <g clip-path="url(#cl{uid})">
    <rect width="{w}" height="{h}" fill="url(#bg{uid})"/>
    <rect width="{w}" height="{h}" fill="url(#dots)" opacity=".5"/>
    <circle cx="{gx}" cy="{gy}" r="{gr}" fill="url(#gl{uid})"><animate attributeName="r" values="{gr*.85:.0f};{gr*1.1:.0f};{gr*.85:.0f}" dur="8s" repeatCount="indefinite"/></circle>
    <rect x="0" y="0" width="{w}" height="1.5" fill="url(#sh{uid})"/>
  </g>
  <rect x=".75" y=".75" width="{w-1.5}" height="{h-1.5}" rx="{r}" fill="none" stroke="url(#bd{uid})" stroke-width="1.5"/>'''


DOTS = f'<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="{LINE}"/></pattern>'


# ------------------------------------------------------------------ banner
def banner():
    W, H = 1200, 460
    code = [
        [("// fikir → çalışan ürün", DIM)],
        [("const ", VIOLET), ("ihtiyac", INK), (" = ", MUTED), ("await ", VIOLET), ("isletme", BLUE), (".dinle", "#7dd3fc"), ("()", MUTED)],
        [("const ", VIOLET), ("plan", INK), (" = ", MUTED), ("await ", VIOLET), ("claude", "#D97757"), (".planla", "#7dd3fc"), ("(ihtiyac)", MUTED)],
        [("const ", VIOLET), ("kod", INK), (" = ", MUTED), ("await ", VIOLET), ("gemini", "#8E75B2"), (".yaz", "#7dd3fc"), ("(plan)", MUTED)],
        [("await ", VIOLET), ("test", "#7dd3fc"), ("(kod)", MUTED), ("        ", MUTED), ("// ✓ geçti", GREEN)],
        [("yayinla", "#7dd3fc"), ("(kod)", MUTED), ("            ", MUTED), ("// 🚀 canlıda", PINK)],
    ]
    ex, ey, ew, eh = 700, 92, 440, 276
    lines = []
    n = len(code)
    for i, toks in enumerate(code):
        t0 = 0.06 + i * 0.1
        spans = "".join(f'<tspan fill="{c}">{e(t)}</tspan>' for t, c in toks)
        lines.append(
            f'<g><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;{t0:.2f};{t0+0.03:.2f};0.92;1" dur="9s" repeatCount="indefinite"/>'
            f'<text x="{ex+56}" y="{ey+78+i*30}" font-family="{MONO}" font-size="14" xml:space="preserve">{spans}</text></g>')
    nums = "".join(f'<text x="{ex+36}" y="{ey+78+i*30}" text-anchor="end" font-family="{MONO}" font-size="13" fill="#3b4656">{i+1}</text>' for i in range(n))
    cursor_y = [ey + 78 + i * 30 - 14 for i in range(n)]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#070a10"/><stop offset="1" stop-color="{BG1}"/></linearGradient>
    <linearGradient id="name" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{BLUE}"/><stop offset=".33" stop-color="{VIOLET}"/><stop offset=".66" stop-color="{PINK}"/><stop offset="1" stop-color="{BLUE}"/>
      <animateTransform attributeName="gradientTransform" type="translate" values="0 0;-1 0" dur="10s" repeatCount="indefinite"/>
    </linearGradient>
    <linearGradient id="nameSpread" href="#name" spreadMethod="repeat"/>
    <radialGradient id="a1"><stop offset="0" stop-color="#3b82f6" stop-opacity=".55"/><stop offset="1" stop-color="#3b82f6" stop-opacity="0"/></radialGradient>
    <radialGradient id="a2"><stop offset="0" stop-color="#8b5cf6" stop-opacity=".5"/><stop offset="1" stop-color="#8b5cf6" stop-opacity="0"/></radialGradient>
    <radialGradient id="a3"><stop offset="0" stop-color="#ec4899" stop-opacity=".35"/><stop offset="1" stop-color="#ec4899" stop-opacity="0"/></radialGradient>
    <linearGradient id="ed" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#161d29" stop-opacity=".96"/><stop offset="1" stop-color="#0d1219" stop-opacity=".96"/></linearGradient>
    <linearGradient id="edb" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{VIOLET}" stop-opacity=".8"/><stop offset=".5" stop-color="{LINE}"/><stop offset="1" stop-color="{BLUE}" stop-opacity=".6"/></linearGradient>
    <pattern id="grid" width="44" height="44" patternUnits="userSpaceOnUse"><path d="M44 0H0V44" fill="none" stroke="#1a2230"/></pattern>
    <radialGradient id="gm"><stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
    <mask id="gridMask"><rect width="{W}" height="{H}" fill="url(#gm)"/></mask>
    <clipPath id="r"><rect width="{W}" height="{H}" rx="24"/></clipPath>
    <filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="18"/></filter>
  </defs>
  <style>
    .in {{ animation: in .9s cubic-bezier(.2,.7,.2,1) backwards }}
    .d1{{animation-delay:.1s}} .d2{{animation-delay:.35s}} .d3{{animation-delay:.6s}} .d4{{animation-delay:.85s}} .d5{{animation-delay:1.1s}}
    @keyframes in {{ from {{ opacity:0; transform: translateY(14px) }} to {{ opacity:1; transform:none }} }}
    .blink {{ animation: b 1.8s ease-in-out infinite }} @keyframes b {{ 50% {{ opacity:.25 }} }}
    .cur {{ animation: c 1s steps(1) infinite }} @keyframes c {{ 50% {{ opacity:0 }} }}
    .float {{ animation: f 6s ease-in-out infinite }} @keyframes f {{ 50% {{ transform: translateY(-8px) }} }}
    .float2 {{ animation: f 7s ease-in-out infinite; animation-delay:-3s }}
  </style>
  <g clip-path="url(#r)">
    <rect width="{W}" height="{H}" fill="url(#bg)"/>
    <rect width="{W}" height="{H}" fill="url(#grid)" mask="url(#gridMask)" opacity=".9"/>
    <circle r="300" fill="url(#a1)"><animateMotion dur="22s" repeatCount="indefinite" path="M160,60 C420,260 60,420 160,60"/></circle>
    <circle r="320" fill="url(#a2)"><animateMotion dur="26s" repeatCount="indefinite" path="M980,380 C760,160 1180,40 980,380"/></circle>
    <circle r="220" fill="url(#a3)"><animateMotion dur="30s" repeatCount="indefinite" path="M620,460 C520,260 820,240 620,460"/></circle>

    <!-- editor -->
    <g class="float">
      <rect x="{ex+10}" y="{ey+20}" width="{ew}" height="{eh}" rx="16" fill="#8b5cf6" opacity=".25" filter="url(#soft)"/>
      <rect x="{ex}" y="{ey}" width="{ew}" height="{eh}" rx="16" fill="url(#ed)" stroke="url(#edb)" stroke-width="1.5"/>
      <path d="M{ex} {ey+44}H{ex+ew}" stroke="{LINE}"/>
      <circle cx="{ex+22}" cy="{ey+22}" r="6" fill="#ff5f57"/><circle cx="{ex+42}" cy="{ey+22}" r="6" fill="#febc2e"/><circle cx="{ex+62}" cy="{ey+22}" r="6" fill="#28c840"/>
      <rect x="{ex+88}" y="{ey+10}" width="128" height="24" rx="7" fill="#0b0f17" stroke="{LINE}"/>
      <text x="{ex+100}" y="{ey+27}" font-family="{MONO}" font-size="12" fill="{MUTED}">proje.ts</text>
      <circle cx="{ex+204}" cy="{ey+22}" r="3.5" fill="{VIOLET}" class="blink"/>
      {nums}
      {"".join(lines)}
      <rect x="{ex+52}" y="{cursor_y[0]}" width="9" height="18" fill="{VIOLET}" opacity=".9" class="cur">
        <animate attributeName="y" values="{';'.join(str(v) for v in cursor_y)};{cursor_y[-1]}" keyTimes="0;{';'.join(f'{(i+1)/(n+1):.2f}' for i in range(n-1))};1" dur="9s" calcMode="discrete" repeatCount="indefinite"/>
      </rect>
    </g>
    <!-- floating chips -->
    <g class="float2">
      <rect x="610" y="58" width="166" height="38" rx="19" fill="#120f1d" stroke="#D97757" stroke-opacity=".7"/>
      <circle cx="632" cy="77" r="6" fill="#D97757"/><text x="646" y="82" font-family="{MONO}" font-size="13" fill="{INK}">Claude</text>
      <text x="712" y="82" font-family="{MONO}" font-size="12" fill="{GREEN}">● aktif</text>
    </g>
    <g class="float">
      <rect x="1030" y="348" width="140" height="38" rx="19" fill="#0e1714" stroke="{GREEN}" stroke-opacity=".7"/>
      <text x="1048" y="372" font-family="{MONO}" font-size="13" fill="{GREEN}">✓ testler</text>
      <text x="1122" y="372" font-family="{MONO}" font-size="13" fill="{INK}">OK</text>
    </g>
    <g class="float2">
      <rect x="640" y="372" width="122" height="38" rx="19" fill="#170f16" stroke="{PINK}" stroke-opacity=".7"/>
      <text x="658" y="396" font-family="{MONO}" font-size="13" fill="{PINK}">🚀 yayında</text>
    </g>
    <rect x=".75" y=".75" width="{W-1.5}" height="{H-1.5}" rx="24" fill="none" stroke="{LINE}" stroke-width="1.5"/>
  </g>

  <g font-family="{MONO}">
    <rect x="64" y="92" width="246" height="32" rx="16" fill="#0f141d" stroke="{LINE}"/>
    <circle cx="84" cy="108" r="5" fill="{GREEN}" class="blink"/>
    <text x="98" y="113" font-size="13.5" fill="{MUTED}">AI ile proje geliştirme</text>
  </g>
  <text x="58" y="222" font-family="{FONT}" font-size="104" font-weight="900" letter-spacing="-4" fill="url(#nameSpread)">Uğurcan</text>
  <text x="64" y="270" font-family="{FONT}" font-size="25" font-weight="600" fill="{INK}">Yapay zekâ modelleri kullanarak</text>
  <text x="64" y="302" font-family="{FONT}" font-size="25" font-weight="600" fill="{INK}">projeler geliştiriyorum<tspan fill="{VIOLET}">.</tspan></text>
  <g font-family="{MONO}" font-size="14" fill="{DIM}">
    <text x="64" y="350">📍 İstanbul</text>
    <circle cx="168" cy="345" r="2.5" fill="#3b4656"/>
    <text x="182" y="350">İşletmeler için web &amp; mobil uygulamalar</text>
  </g>
  <g>
    <rect x="64" y="378" width="56" height="4" rx="2" fill="{BLUE}"/><rect x="126" y="378" width="28" height="4" rx="2" fill="{VIOLET}"/><rect x="160" y="378" width="14" height="4" rx="2" fill="{PINK}"/>
  </g>
</svg>
'''


# ------------------------------------------------------------ section titles
def section(num, title, sub, c, fname):
    W, H = 1200, 120
    write(fname, f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <linearGradient id="n" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c}"/><stop offset="1" stop-color="{c}" stop-opacity=".15"/></linearGradient>
    <linearGradient id="l" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{c}"/><stop offset=".4" stop-color="{c}" stop-opacity=".25"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></linearGradient>
    <linearGradient id="s" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
      <animateTransform attributeName="gradientTransform" type="translate" values="-1 0;1.5 0" dur="5s" repeatCount="indefinite"/></linearGradient>
  </defs>
  <text x="0" y="90" font-family="{FONT}" font-size="92" font-weight="900" letter-spacing="-4" fill="none" stroke="url(#n)" stroke-width="1.6">{num}</text>
  <text x="128" y="62" font-family="{FONT}" font-size="36" font-weight="800" letter-spacing="-.5" fill="{INK}">{e(title)}</text>
  <text x="130" y="92" font-family="{FONT}" font-size="16" fill="{MUTED}">{e(sub)}</text>
  <rect x="130" y="112" width="1068" height="2" rx="1" fill="url(#l)"/>
  <rect x="130" y="112" width="380" height="2" fill="url(#s)" opacity=".55"/>
  <circle cx="1190" cy="50" r="5" fill="{c}"><animate attributeName="opacity" values="1;.3;1" dur="2s" repeatCount="indefinite"/></circle>
</svg>
''')


# ------------------------------------------------------------------ stats
def stats():
    items = [("7", "Proje", "web & mobil uygulama", BLUE), ("5", "Sektör", "spor · perakende · eğitim…", VIOLET),
             ("2", "Aktif geliştirme", "RetailPulse · RandevuAI", PINK), ("3", "Platform", "Web · iOS · Android", GREEN)]
    W, H, gap = 1200, 128, 16
    cw = (W - gap * 3) / 4
    defs, body = [DOTS], []
    for i, (n, t, s, c) in enumerate(items):
        x = i * (cw + gap)
        defs.append(card_defs(i, c, round(cw), H, 18))
        body.append(f'<g transform="translate({x:.1f},0)">{card_body(i, round(cw), H, 18, (cw - 20, 10, 120))}'
                    f'<text x="26" y="84" font-family="{FONT}" font-size="58" font-weight="900" letter-spacing="-2" fill="{c}">{n}</text>'
                    f'<text x="{26 + 36 * len(n) + 12}" y="66" font-family="{FONT}" font-size="17" font-weight="700" fill="{INK}">{e(t)}</text>'
                    f'<text x="{26 + 36 * len(n) + 12}" y="89" font-family="{MONO}" font-size="12" fill="{DIM}">{e(s)}</text></g>')
    write("istatistik.svg", f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs>{"".join(defs)}</defs>{"".join(body)}</svg>\n')


# ---------------------------------------------------------------- process
def process():
    steps = [("💡", "Fikir & İhtiyaç", ["İşletmenin sorununu dinler,", "iş akışını ve ekranları", "kurgularım."], BLUE),
             ("🤖", "AI ile Geliştirme", ["Claude, Gemini ve ChatGPT", "ile kodu birlikte yazar,", "adım adım yönlendiririm."], VIOLET),
             ("🚀", "Test & Yayın", ["Gerçek senaryolarla dener,", "düzeltir ve kullanıma", "hazır hale getiririm."], PINK)]
    W, H, cw, gap = 1200, 250, 352, 72
    defs, body = [DOTS, f'''<linearGradient id="flow" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{BLUE}"/><stop offset=".5" stop-color="{VIOLET}"/><stop offset="1" stop-color="{PINK}"/></linearGradient>'''], []
    for i, (ico, t, lines, c) in enumerate(steps):
        x = i * (cw + gap)
        defs.append(card_defs(i, c, cw, H, 20))
        txt = "".join(f'<text x="30" y="{160 + j * 24}" font-family="{FONT}" font-size="16" fill="{MUTED}">{e(l)}</text>' for j, l in enumerate(lines))
        body.append(f'''<g transform="translate({x},0)">{card_body(i, cw, H, 20, (60, 40, 200))}
    <rect x="28" y="30" width="60" height="60" rx="16" fill="{c}" fill-opacity=".12" stroke="{c}" stroke-opacity=".5"/>
    <text x="58" y="70" text-anchor="middle" font-size="28">{ico}</text>
    <text x="{cw-28}" y="62" text-anchor="end" font-family="{MONO}" font-size="13" font-weight="700" fill="{c}">ADIM 0{i+1}</text>
    <text x="30" y="126" font-family="{FONT}" font-size="22" font-weight="800" fill="{INK}">{e(t)}</text>{txt}</g>''')
    conn = []
    for i in range(2):
        x1 = (i + 1) * cw + i * gap
        x2 = x1 + gap
        conn.append(f'<path d="M{x1+6} {H/2}H{x2-6}" stroke="url(#flow)" stroke-width="2" stroke-dasharray="4 6" opacity=".7"/>'
                    f'<circle r="5" fill="#fff"><animateMotion dur="1.6s" begin="-{i*0.8}s" repeatCount="indefinite" path="M{x1+6},{H/2} L{x2-6},{H/2}"/></circle>'
                    f'<path d="M{x2-14} {H/2-6}L{x2-6} {H/2}L{x2-14} {H/2+6}" fill="none" stroke="{PINK if i else VIOLET}" stroke-width="2"/>')
    write("surec.svg", f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs>{"".join(defs)}</defs>{"".join(body)}{"".join(conn)}</svg>\n')


# ------------------------------------------------------------------ tools
def tools():
    ai = [("Claude", "#D97757"), ("ChatGPT", "#10A37F"), ("Gemini", "#8E75B2"), ("DeepSeek", "#4D6BFE"), ("Qwen", "#615CED"), ("Ollama", "#e6edf3"), ("Antigravity", "#4285F4")]
    tech = [("TypeScript", "#3178C6"), ("JavaScript", "#F7DF1E"), ("Next.js", "#e6edf3"), ("React", "#61DAFB"), ("React Native", "#61DAFB"), ("Expo", "#e6edf3"), ("Tailwind", "#38BDF8"),
            ("Python", "#FFD43B"), ("Flask", "#e6edf3"), ("Supabase", "#3ECF8E"), ("PostgreSQL", "#6b8cff"), ("SQLite", "#7AB8E0"), ("Firebase", "#FFCA28")]
    W, H, PW = 1200, 310, 592
    defs, body = [DOTS], []

    def panel(i, x, ico, title, sub, items, c, big=False, note=None):
        defs.append(card_defs(i, c, PW, H, 22))
        out = [f'<g transform="translate({x},0)">{card_body(i, PW, H, 22, (PW - 60, 20, 240))}',
               f'<rect x="28" y="28" width="48" height="48" rx="14" fill="{c}" fill-opacity=".12" stroke="{c}" stroke-opacity=".5"/><text x="52" y="60" text-anchor="middle" font-size="22">{ico}</text>',
               f'<text x="92" y="50" font-family="{FONT}" font-size="21" font-weight="800" fill="{INK}">{e(title)}</text>',
               f'<text x="92" y="72" font-family="{MONO}" font-size="12.5" fill="{DIM}">{e(sub)}</text>']
        cx, cy = 28, 104
        for k, (name, col) in enumerate(items):
            ch, fs, cw8 = (50, 16, 10.2) if big else (38, 13.5, 8.3)
            w = 50 + len(name) * cw8
            if cx + w > PW - 24:
                cx, cy = 28, cy + ch + 12
            out.append(f'<rect x="{cx}" y="{cy}" width="{w:.0f}" height="{ch}" rx="{ch*.32:.0f}" fill="{col}" fill-opacity=".09" stroke="{col}" stroke-opacity=".4"/>'
                       f'<circle cx="{cx+21}" cy="{cy+ch/2}" r="{6.5 if big else 5.5}" fill="{col}"><animate attributeName="opacity" values="1;.3;1" dur="2.6s" begin="{k*0.22:.2f}s" repeatCount="indefinite"/></circle>'
                       f'<text x="{cx+36}" y="{cy+ch/2+fs*.36:.1f}" font-family="{MONO}" font-size="{fs}" font-weight="600" fill="{INK}">{e(name)}</text>')
            cx += w + 12
        if note:
            out.append(f'<rect x="28" y="{H-74}" width="3" height="44" rx="1.5" fill="{c}"/>'
                       f'<text x="44" y="{H-56}" font-family="{FONT}" font-size="15" font-style="italic" fill="{MUTED}">{e(note[0])}</text>'
                       f'<text x="44" y="{H-34}" font-family="{FONT}" font-size="15" font-style="italic" fill="{MUTED}">{e(note[1])}</text>')
        out.append('</g>')
        body.append("".join(out))

    panel(0, 0, "🧠", "Yapay zekâ modelleri", "birlikte kod yazdığım modeller", ai, VIOLET, big=True, note=("Fikri, iş akışını ve kullanıcı deneyimini ben kurguluyorum;", "kodu bu modellerle birlikte yazıp test ediyorum."))
    panel(1, 608, "🧩", "Teknolojiler", "projelerimde kullandıklarım", tech, BLUE)
    write("araclar.svg", f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs>{"".join(defs)}</defs>{"".join(body)}</svg>\n')


# --------------------------------------------------------------- projects
def chips(techs, c, x, y, size=12.5):
    out = []
    for t in techs:
        w = 22 + len(t) * 7.7
        out.append(f'<rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="28" rx="9" fill="{c}" fill-opacity=".1" stroke="{c}" stroke-opacity=".45"/>'
                   f'<text x="{x + w/2:.0f}" y="{y+18.5}" text-anchor="middle" font-family="{MONO}" font-size="{size}" fill="{c}">{e(t)}</text>')
        x += w + 8
    return "".join(out)


def status(d, right, y=26):
    dw = 40 + len(d) * 7.6
    dx = right - dw
    return (f'<rect x="{dx:.0f}" y="{y}" width="{dw:.0f}" height="28" rx="14" fill="#0b0f17" stroke="{GREEN}" stroke-opacity=".5"/>'
            f'<circle cx="{dx+17:.0f}" cy="{y+14}" r="4.5" fill="{GREEN}"><animate attributeName="opacity" values="1;.25;1" dur="1.6s" repeatCount="indefinite"/></circle>'
            f'<text x="{dx+29:.0f}" y="{y+18.5}" font-family="{MONO}" font-size="12" fill="{GREEN}">{e(d)}</text>')


def featured(p):
    W, H, c = 1200, 340, p["renk"]
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs>{DOTS}{card_defs("f", c, W, H, 24)}</defs>{card_body("f", W, H, 24, (140, 60, 340))}']
    o.append(f'<rect x="36" y="36" width="68" height="68" rx="18" fill="{c}" fill-opacity=".14" stroke="{c}" stroke-opacity=".55"/><text x="70" y="82" text-anchor="middle" font-size="34">{p["emoji"]}</text>')
    o.append(f'<text x="124" y="66" font-family="{FONT}" font-size="31" font-weight="900" letter-spacing="-.5" fill="{INK}">{e(p["baslik"])}</text>')
    o.append(f'<text x="125" y="94" font-family="{MONO}" font-size="13.5" fill="{c}">{e(p["tur"])}</text>')
    o.append(f'<text x="36" y="132" font-family="{MONO}" font-size="12" font-weight="700" fill="{DIM}" letter-spacing="2">ÖNE ÇIKAN PROJE</text>')
    for i, l in enumerate(wrap(p["aciklama"], 44)[:3]):
        o.append(f'<text x="36" y="{166 + i*26}" font-family="{FONT}" font-size="18" fill="{MUTED}">{e(l)}</text>')
    o.append(chips(p["teknolojiler"], c, 36, 278))
    if p.get("durum"):
        o.append(status(p["durum"], W - 32))
    feats = p.get("ozellikler") or []
    fx0, fy0, fw, fh = 520, 76, 316, 112
    for i, (t, d) in enumerate(feats[:4]):
        x, y = fx0 + (i % 2) * (fw + 16), fy0 + (i // 2) * (fh + 16)
        o.append(f'<rect x="{x}" y="{y}" width="{fw}" height="{fh}" rx="14" fill="#0b0f17" fill-opacity=".6" stroke="{LINE}"/>'
                 f'<rect x="{x}" y="{y+18}" width="3" height="26" rx="1.5" fill="{c}"/>'
                 f'<text x="{x+20}" y="{y+37}" font-family="{FONT}" font-size="16.5" font-weight="700" fill="{INK}">{e(t)}</text>')
        for j, l in enumerate(wrap(d, 36)[:2]):
            o.append(f'<text x="{x+20}" y="{y+64 + j*21}" font-family="{FONT}" font-size="14" fill="{MUTED}">{e(l)}</text>')
    o.append('</svg>\n')
    return "".join(o)


def half(p):
    W, H, c = 592, 360, p["renk"]
    u = p["slug"]
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs>{DOTS}{card_defs(u, c, W, H, 22)}</defs>{card_body(u, W, H, 22, (80, 40, 240))}']
    o.append(f'<rect x="28" y="28" width="58" height="58" rx="16" fill="{c}" fill-opacity=".14" stroke="{c}" stroke-opacity=".55"/><text x="57" y="68" text-anchor="middle" font-size="28">{p["emoji"]}</text>')
    o.append(f'<text x="102" y="54" font-family="{FONT}" font-size="22" font-weight="800" fill="{INK}">{e(p["baslik"])}</text>')
    o.append(f'<text x="103" y="78" font-family="{MONO}" font-size="12.5" fill="{c}">{e(p["tur"])}</text>')
    if p.get("durum"):
        o.append(status(p["durum"], W - 24, 24))
    for i, l in enumerate(wrap(p["aciklama"], 56)[:2]):
        o.append(f'<text x="28" y="{122 + i*23}" font-family="{FONT}" font-size="15.5" fill="{MUTED}">{e(l)}</text>')
    feats = p.get("ozellikler") or []
    if feats:
        o.append(f'<path d="M28 172H{W-28}" stroke="{LINE}"/>')
        for i, (t, d) in enumerate(feats[:4]):
            x, y = 28 + (i % 2) * 272, 204 + (i // 2) * 44
            o.append(f'<rect x="{x}" y="{y-13}" width="16" height="16" rx="5" fill="{c}" fill-opacity=".18" stroke="{c}" stroke-opacity=".6"/>'
                     f'<path d="M{x+4.5} {y-5}l3 3 5-5.5" fill="none" stroke="{c}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
                     f'<text x="{x+26}" y="{y}" font-family="{FONT}" font-size="14.5" font-weight="600" fill="#d1d9e0">{e(t)}</text>')
    else:
        o.append(f'<rect x="28" y="176" width="{W-56}" height="96" rx="14" fill="none" stroke="{LINE}" stroke-dasharray="5 6"/>'
                 f'<text x="{W/2}" y="220" text-anchor="middle" font-family="{FONT}" font-size="15.5" fill="{MUTED}">Yapım aşamasında</text>'
                 f'<text x="{W/2}" y="244" text-anchor="middle" font-family="{MONO}" font-size="12.5" fill="{DIM}">detaylar yakında</text>')
    o.append(chips(p["teknolojiler"], c, 28, H - 58, 12))
    o.append('</svg>\n')
    return "".join(o)


def footer():
    W, H = 1200, 170
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{BLUE}" stop-opacity="0"/><stop offset=".25" stop-color="{BLUE}"/><stop offset=".5" stop-color="{VIOLET}"/><stop offset=".75" stop-color="{PINK}"/><stop offset="1" stop-color="{PINK}" stop-opacity="0"/></linearGradient>
    <radialGradient id="glow"><stop offset="0" stop-color="{VIOLET}" stop-opacity=".25"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>
  </defs>
  <ellipse cx="600" cy="40" rx="420" ry="70" fill="url(#glow)"/>
  <path d="M0 40 C 200 10, 400 70, 600 40 S 1000 10, 1200 40" fill="none" stroke="url(#g)" stroke-width="2">
    <animate attributeName="d" dur="8s" repeatCount="indefinite" values="M0 40 C 200 10, 400 70, 600 40 S 1000 10, 1200 40;M0 40 C 200 70, 400 10, 600 40 S 1000 70, 1200 40;M0 40 C 200 10, 400 70, 600 40 S 1000 10, 1200 40"/>
  </path>
  <circle r="4" fill="#fff"><animateMotion dur="6s" repeatCount="indefinite" path="M0 40 C 200 10, 400 70, 600 40 S 1000 10, 1200 40"/></circle>
  <text x="600" y="108" text-anchor="middle" font-family="{FONT}" font-size="21" font-weight="700" fill="{INK}">Sürekli öğreniyor, üretiyor ve yeni projeler geliştiriyorum.</text>
  <text x="600" y="142" text-anchor="middle" font-family="{MONO}" font-size="13.5" fill="{DIM}">📍 İstanbul   ·   𝕏 x.com/canky29</text>
</svg>
'''


def main():
    write("banner.svg", banner())
    section("01", "Hakkımda", "Kim olduğum ve nasıl çalıştığım", BLUE, "sec-hakkimda.svg")
    section("02", "Çalışma Şeklim", "Fikirden yayındaki ürüne", VIOLET, "sec-surec.svg")
    section("03", "Araçlar", "Kullandığım AI modelleri ve projelerimdeki teknolojiler", PINK, "sec-araclar.svg")
    section("04", "Projeler", "Geliştirdiğim uygulamalardan seçmeler", GREEN, "sec-projeler.svg")
    stats(); process(); tools()
    write("footer.svg", footer())

    projeler = json.load(open(os.path.join(ROOT, "tools", "projeler.json"), encoding="utf-8"))
    imgs = []
    first, rest = projeler[0], projeler[1:]
    write(f"proje-{first['slug']}.svg", featured(first))
    imgs.append(f'<img src="./assets/proje-{first["slug"]}.svg" width="100%" alt="{e(first["baslik"])}" />')
    for i in range(0, len(rest), 2):
        row = []
        for p in rest[i:i+2]:
            write(f"proje-{p['slug']}.svg", half(p))
            row.append(f'<img src="./assets/proje-{p["slug"]}.svg" width="49%" alt="{e(p["baslik"])}" />')
        imgs.append('<p align="center">\n' + "\n".join(row) + '\n</p>')
    block = "<!-- PROJELER:BASLA -->\n" + "\n\n".join(imgs) + "\n<!-- PROJELER:BITIR -->"
    path = os.path.join(ROOT, "README.md")
    s = open(path, encoding="utf-8").read()
    s = re.sub(r"<!-- PROJELER:BASLA -->.*?<!-- PROJELER:BITIR -->", lambda m: block, s, flags=re.S)
    open(path, "w", encoding="utf-8").write(s)
    print(f"Görseller ve {len(projeler)} proje kartı üretildi.")


if __name__ == "__main__":
    main()
