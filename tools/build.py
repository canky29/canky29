"""Proje kartlarını üretir.

Yeni kart eklemek için tools/one_cikan.json (öne çıkan), tools/it_projeler.json (ev laboratuvarı)
veya tools/projeler.json (yazılım projeleri) dosyasına bir kayıt ekleyip
şunu çalıştırın:  python3 tools/build.py
Kartlar assets/proje-<slug>.svg olarak yazılır ve README'deki
IT, LAB ve PROJELER bölümleri otomatik güncellenir.
"""
import json, os, re, textwrap
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
MONO = "'SF Mono', Consolas, 'Liberation Mono', Menlo, monospace"
W, H = 1200, 270


def wrap(text, width):
    return textwrap.wrap(text, width=width)


def card(p):
    c = p["renk"]
    e = escape
    out = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#161b22"/><stop offset="1" stop-color="#0d1117"/></linearGradient>
    <linearGradient id="shine" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{c}" stop-opacity="0"/><stop offset=".5" stop-color="{c}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/>
      <animateTransform attributeName="gradientTransform" type="translate" values="-1 0;1 0" dur="5s" repeatCount="indefinite"/>
    </linearGradient>
    <radialGradient id="glow"><stop offset="0" stop-color="{c}" stop-opacity=".22"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>
    <clipPath id="clip"><rect width="{W}" height="{H}" rx="16"/></clipPath>
  </defs>
  <style>.blink{{animation:b 2s ease-in-out infinite}}@keyframes b{{50%{{opacity:.3}}}}</style>
  <g clip-path="url(#clip)">
    <rect width="{W}" height="{H}" fill="url(#bg)"/>
    <circle cx="120" cy="40" r="200" fill="url(#glow)"><animate attributeName="r" values="180;230;180" dur="7s" repeatCount="indefinite"/></circle>
    <rect width="4" height="{H}" fill="{c}" opacity=".9"/>
    <rect x="0" y="0" width="{W}" height="2" fill="url(#shine)"/>
  </g>
  <rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="16" fill="none" stroke="#30363d"/>''']

    # sol panel
    out.append(f'<text x="36" y="62" font-size="30">{p["emoji"]}</text>')
    out.append(f'<text x="80" y="58" font-family="{FONT}" font-size="25" font-weight="700" fill="#e6edf3">{e(p["baslik"])}</text>')
    out.append(f'<text x="81" y="82" font-family="{MONO}" font-size="13" fill="{c}">{e(p["tur"])}</text>')
    for i, line in enumerate(wrap(p["aciklama"], 46)[:3]):
        out.append(f'<text x="36" y="{124 + i*23}" font-family="{FONT}" font-size="16" fill="#8b949e">{e(line)}</text>')
    x = 36
    for t in p["teknolojiler"]:
        w = 18 + len(t) * 7.6
        out.append(f'<rect x="{x}" y="212" width="{w:.0f}" height="26" rx="13" fill="{c}" fill-opacity=".12" stroke="{c}" stroke-opacity=".45"/>'
                   f'<text x="{x + w/2:.0f}" y="229.5" text-anchor="middle" font-family="{MONO}" font-size="12.5" fill="{c}">{e(t)}</text>')
        x += w + 8

    # durum rozeti
    if p.get("durum"):
        d = p["durum"]
        dw = 34 + len(d) * 7.4
        dx = W - 28 - dw
        out.append(f'<rect x="{dx:.0f}" y="22" width="{dw:.0f}" height="26" rx="13" fill="#0d1117" stroke="#30363d"/>'
                   f'<circle cx="{dx+16:.0f}" cy="35" r="4" fill="#22c55e" class="blink"/>'
                   f'<text x="{dx+27:.0f}" y="39.5" font-family="{MONO}" font-size="12" fill="#8b949e">{e(d)}</text>')

    # ayırıcı
    out.append(f'<line x1="470" y1="34" x2="470" y2="{H-34}" stroke="#30363d"/>')

    # sağ panel: özellikler
    feats = p.get("ozellikler") or []
    if feats:
        cols = [505, 855]
        rows = [70, 160] if len(feats) > 2 else [110]
        for i, (title, text) in enumerate(feats[:4]):
            fx, fy = cols[i % 2], rows[min(i // 2, len(rows) - 1)]
            out.append(f'<circle cx="{fx+5}" cy="{fy-5}" r="4" fill="{c}"/>')
            out.append(f'<text x="{fx+18}" y="{fy}" font-family="{FONT}" font-size="16" font-weight="600" fill="#e6edf3">{e(title)}</text>')
            for j, line in enumerate(wrap(text, 40)[:2]):
                out.append(f'<text x="{fx+18}" y="{fy + 26 + j*21}" font-family="{FONT}" font-size="14.5" fill="#8b949e">{e(line)}</text>')
    else:
        out.append(f'<rect x="505" y="60" width="660" height="150" rx="12" fill="none" stroke="#30363d" stroke-dasharray="5 6"/>'
                   f'<text x="835" y="132" text-anchor="middle" font-family="{FONT}" font-size="16" fill="#8b949e">Yapım aşamasında</text>'
                   f'<text x="835" y="156" text-anchor="middle" font-family="{MONO}" font-size="13" fill="#6e7681">detaylar yakında</text>')
    out.append('</svg>')
    return "\n".join(out)


LISTELER = [
    # (json dosyası, README işaretleyici adı)
    ("one_cikan.json", "IT"),
    ("it_projeler.json", "LAB"),
    ("projeler.json", "PROJELER"),
]


def main():
    path = os.path.join(ROOT, "README.md")
    s = open(path, encoding="utf-8").read()
    for dosya, isaret in LISTELER:
        projeler = json.load(open(os.path.join(ROOT, "tools", dosya), encoding="utf-8"))
        imgs = []
        for p in projeler:
            name = f"proje-{p['slug']}.svg"
            open(os.path.join(ROOT, "assets", name), "w", encoding="utf-8").write(card(p))
            img = f'<img src="./assets/{name}" width="100%" alt="{escape(p["baslik"])}" />'
            if p.get("link"):
                img = f'<a href="{p["link"]}">{img}</a>'
            imgs.append(img)
        block = f"<!-- {isaret}:BASLA -->\n" + "\n<br/>\n".join(imgs) + f"\n<!-- {isaret}:BITIR -->"
        s = re.sub(rf"<!-- {isaret}:BASLA -->.*?<!-- {isaret}:BITIR -->", lambda m: block, s, flags=re.S)
        print(f"{dosya}: {len(projeler)} kart üretildi.")
    open(path, "w", encoding="utf-8").write(s)


if __name__ == "__main__":
    main()
