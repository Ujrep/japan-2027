import json, pathlib
B = pathlib.Path(__file__).parent
M = json.loads((B / "mapdata.json").read_text())
OX = 372  # main map offset; inset lives in 0..255
import sys; sys.path.insert(0, str(B))
from proj import mx, my, S, ILON, ILON1, ILAT, ILAT1, IX, IY, IW, IH
def xy(lon, lat): return round(mx(lon) + OX, 1), round(my(lat), 1)
def ixy(lon, lat): return round(IX + (mx(lon) - mx(ILON)) * S, 1), round(IY + (my(lat) - my(ILAT)) * S, 1)
N = {"tokyo":(139.767,35.681),"kanazawa":(136.656,36.578),"kyoto":(135.758,34.985),"osaka":(135.501,34.666),"koyasan":(135.586,34.213),
     "nara":(135.805,34.685),"himeji":(134.691,34.827),"kix":(135.244,34.434),"hakone":(139.02,35.23)}
L = {"hokuriku":[N["tokyo"],(139.62,35.91),(139.01,36.32),(138.63,36.34),(138.19,36.64),(137.86,37.0),(137.21,36.70),N["kanazawa"]],
     "thunder":[N["kanazawa"],(136.45,36.40),(136.22,36.06),(136.06,35.65),(136.03,35.41),(135.92,35.12),N["kyoto"]],
     "kyo":[N["kyoto"],(135.62,34.84),N["osaka"]],
     "nankai":[N["osaka"],(135.52,34.5),(135.6,34.32),N["koyasan"]]}
TRIPS = [("tokyo","hakone"),("kyoto","nara"),("osaka","himeji"),("osaka","kix")]
COL = {"hokuriku":"var(--ind)","thunder":"var(--gold)","kyo":"#3d7a4f","nankai":"var(--red)"}
def smooth(pts):
    if len(pts) < 3: return "M" + " L".join(f"{x} {y}" for x, y in pts)
    d = f"M{pts[0][0]} {pts[0][1]}"
    for i in range(len(pts) - 1):
        p0 = pts[max(i - 1, 0)]; p1 = pts[i]; p2 = pts[i + 1]; p3 = pts[min(i + 2, len(pts) - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6); c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]} {p2[1]}"
    return d
def lines(f, w=6):
    out = []
    for k, pts in L.items():
        d = smooth([f(*p) for p in pts])
        out.append(f'<path class="case" d="{d}" stroke-width="{w+4}"/><path d="{d}" stroke="{COL[k]}" stroke-width="{w}"/>')
    for a, b in TRIPS:
        (x1, y1), (x2, y2) = f(*N[a]), f(*N[b])
        out.append(f'<path class="trip" d="M{x1} {y1} L{x2} {y2}"/>')
    return "".join(out)
def tw(t, fs, bold=False): return len(t) * fs * (0.6 if bold else 0.54)
def pill(x, y, name, sub, anchor="start", big=True):
    fs, ss = (16, 11.5) if big else (14, 11)
    w = max(tw(name, fs, True), tw(sub, ss)) + 18; h = 40 if sub else 26
    rx = x if anchor == "start" else x - w if anchor == "end" else x - w / 2
    t = f'<rect class="pill" x="{rx:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h}" rx="8"/>'
    t += f'<text class="pn" x="{rx+9:.1f}" y="{y+17:.1f}" style="font-size:{fs}px">{name}</text>'
    if sub: t += f'<text class="ps" x="{rx+9:.1f}" y="{y+33:.1f}">{sub}</text>'
    return t
def node(k, f, r, lab="", main=True):
    x, y = f(*N[k])
    cls = "dot" if main else "dot2"
    return (f'<g class="node" data-n="{k}" tabindex="0" role="button" aria-label="{k.capitalize() if k!="kix" else "Kansai Airport"}: go to its day">'
            f'<circle class="halo" cx="{x}" cy="{y}" r="{r*2.3:.0f}"/><circle class="{cls}" cx="{x}" cy="{y}" r="{r}"/>{lab}</g>')
def at(f, k, dx, dy): x, y = f(*N[k]); return x + dx, y + dy
fx, fy = xy(138.727, 35.361)
ins = f"translate({IX} {IY}) scale({S}) translate({-mx(ILON):.2f} {-my(ILAT):.2f})"
bx0, by0 = xy(ILON, ILAT); bx1, by1 = xy(ILON1, ILAT1)
legend = [("var(--ind)","Hokuriku Shinkansen","Tokyo → Kanazawa"),("var(--gold)","Shinkansen + Thunderbird","via Tsuruga"),
          ("#3d7a4f","Local trains","Kyoto → Osaka"),("var(--red)","Nankai Koya line","Osaka ↔ Koyasan")]
LX, LY = OX + 418, 418
leg = f'<g class="legend"><rect x="{LX}" y="{LY}" width="272" height="88" rx="10"/>'
for i, (c, a, b) in enumerate(legend):
    y = LY + 16 + i * 15
    leg += f'<path d="M{LX+12} {y} H{LX+34}" stroke="{c}" stroke-width="5" stroke-linecap="round"/><text x="{LX+42}" y="{y+4}" class="lt">{a}<tspan class="ls"> · {b}</tspan></text>'
y = LY + 16 + 4 * 15
leg += f'<path d="M{LX+12} {y} H{LX+34}" class="trip"/><text x="{LX+42}" y="{y+4}" class="lt">Day trip or airport</text></g>'

SVG = f'''<div class="mapwrap" tabindex="0" aria-label="Route map, scrolls sideways on small screens"><svg class="route" viewBox="0 0 1072 513" role="img" aria-label="Map of central Japan with the route: Tokyo to Kanazawa by Hokuriku Shinkansen, Kanazawa to Kyoto via Tsuruga, Kyoto to Koyasan via Osaka, Koyasan to Osaka, then home from Kansai Airport. Day trips to Hakone, Nara and Himeji. A close-up of the Kansai area sits on the left.">
  <defs>
    <linearGradient id="seag" x1="0" y1="0" x2="0" y2="1"><stop offset="0" class="sea1"/><stop offset="1" class="sea2"/></linearGradient>
    <filter id="lsh" x="-5%" y="-5%" width="110%" height="110%"><feDropShadow dx="0" dy="2" stdDeviation="2.5" flood-opacity=".18"/></filter>
    <clipPath id="landclip"><path d="{M["land"]}"/></clipPath>
    <clipPath id="mclip"><rect x="{OX}" y="0" width="700" height="513" rx="14"/></clipPath>
    <clipPath id="iclip"><rect x="{IX}" y="{IY}" width="{IW}" height="{IH}" rx="12"/></clipPath>
  </defs>
  <g clip-path="url(#mclip)">
    <rect x="{OX}" width="700" height="513" fill="url(#seag)"/>
    <g class="grat">{"".join(f'<path d="M{xy(l,38)[0]} 0 V513"/>' for l in range(135,141))}{"".join(f'<path d="M{OX} {xy(135,la)[1]} H{OX+700}"/>' for la in range(34,38))}</g>
    <g transform="translate({OX} 0)"><path class="land" filter="url(#lsh)" d="{M["land"]}"/><image class="terrain" href="map/main.jpg" x="0" y="0" width="700" height="513" preserveAspectRatio="none" clip-path="url(#landclip)"/><path class="lake" d="{M["biwa"]}"/><path class="coast" d="{M["land"]}"/></g>
    <text class="sea-l" x="{OX+400}" y="58">Sea of Japan</text><text class="sea-l" x="{OX+250}" y="495">Pacific Ocean</text>
    <rect class="zoombox" x="{bx0}" y="{by0}" width="{bx1-bx0:.1f}" height="{by1-by0:.1f}" rx="6"/>
    <path d="M{fx-11} {fy+8} L{fx} {fy-9} L{fx+11} {fy+8}Z" class="fuji"/><path d="M{fx-4} {fy-3} L{fx} {fy-9} L{fx+4} {fy-3}Z" fill="#fff"/>
    <text class="hl" x="{fx+14}" y="{fy+5}">Mt Fuji</text>
    <g fill="none" stroke-linecap="round" stroke-linejoin="round">{lines(xy)}</g>
    {leg}
    {node("tokyo", xy, 10, pill(*at(xy,"tokyo",-14,-58), "Tokyo", "Days 1–5 · 5 nights", "end"))}
    {node("kanazawa", xy, 9, pill(*at(xy,"kanazawa",-16,-20), "Kanazawa", "Day 6 · 1 night", "end"))}
    {node("hakone", xy, 6, pill(*at(xy,"hakone",-12,4), "Hakone", "Day 3 · day trip", "end", False), False)}
    {"".join(node(k, xy, 5, "", False) for k in ("kyoto","osaka","koyasan","nara","himeji","kix"))}
    <text class="hl" x="{bx0+4}" y="{by1+16}">Kansai, see close-up</text>
  </g>
  <rect class="frame" x="{OX}" y="0" width="700" height="513" rx="14"/>
  <text class="credit-m" x="{OX+692}" y="14" text-anchor="end">Terrain: GSI Japan · Coastline: Natural Earth</text>
  <text class="ititle" x="{IX}" y="{IY-12}">Kansai close-up</text>
  <g clip-path="url(#iclip)">
    <rect x="{IX}" y="{IY}" width="{IW}" height="{IH}" fill="url(#seag)"/>
    <g transform="{ins}"><path class="land" d="{M["land"]}" vector-effect="non-scaling-stroke"/><image class="terrain" href="map/kansai.jpg" x="{mx(ILON):.2f}" y="{my(ILAT):.2f}" width="{IW/S:.2f}" height="{IH/S:.2f}" preserveAspectRatio="none" clip-path="url(#landclip)"/><path class="lake" d="{M["biwa"]}" vector-effect="non-scaling-stroke"/><path class="coast" d="{M["land"]}" vector-effect="non-scaling-stroke"/></g>
    <g fill="none" stroke-linecap="round" stroke-linejoin="round">{lines(ixy, 5)}</g>
    {node("kyoto", ixy, 9, pill(*at(ixy,"kyoto",-14,-22), "Kyoto", "Days 7–10 · 4 nights", "end"))}
    {node("osaka", ixy, 9, pill(*at(ixy,"osaka",-14,13), "Osaka", "Days 12–15 · 3 nights", "end"))}
    {node("koyasan", ixy, 8, pill(*at(ixy,"koyasan",-14,-26), "Koyasan", "Day 11 · 1 night", "end", False))}
    {node("nara", ixy, 6, pill(*at(ixy,"nara",-14,14), "Nara", "Day 8", "start", False), False)}
    {node("himeji", ixy, 6, pill(*at(ixy,"himeji",-14,-50), "Himeji", "Day 14", "start", False), False)}
    {node("kix", ixy, 6, pill(*at(ixy,"kix",-14,-7), "KIX ✈", "Day 15, fly home", "end", False), False)}
  </g>
  <rect class="frame" x="{IX}" y="{IY}" width="{IW}" height="{IH}" rx="12"/>
</svg></div><p class="maphint">Swipe the map sideways to see all of it.</p>'''
MAPCSS = '''
.mapwrap{overflow-x:auto;margin-top:20px}.mapwrap svg.route{margin-top:0}.maphint{display:none;font-size:13px;color:var(--mute);margin:6px 0 0}
@media(max-width:720px){.mapwrap svg.route{width:860px;max-width:none}.maphint{display:block}}
svg.route{max-height:none!important}
.route .sea1{stop-color:light-dark(#e8f1f8,#101a2b)}.route .sea2{stop-color:light-dark(#d4e5f2,#14213a)}
.route .land{fill:light-dark(#fbf8f1,#262f42);stroke:light-dark(#b8c6d2,#3b4762);stroke-width:.9;stroke-linejoin:round}
.route .coast{fill:none;stroke:light-dark(#9fb3c4,#3b4762);stroke-width:.8;stroke-linejoin:round}
.route .terrain{opacity:1}
@media(prefers-color-scheme:dark){.route .terrain{opacity:.42}}:root[data-theme=dark] .route .terrain{opacity:.42}:root[data-theme=light] .route .terrain{opacity:1}
.route .credit-m{font-size:9.5px;fill:light-dark(#5b6170,#a3aabb);paint-order:stroke;stroke:light-dark(rgba(255,255,255,.8),rgba(15,20,32,.8));stroke-width:3px}
.route .lake{fill:light-dark(#dcebf5,#132036);stroke:light-dark(#b8c6d2,#3b4762);stroke-width:.7}
.route .grat path{stroke:light-dark(#c4d6e6,#1d2b44);stroke-width:1;stroke-dasharray:2 5;fill:none}
.route .frame{fill:none;stroke:var(--rule);stroke-width:1.5}
.route .zoombox{fill:none;stroke:var(--mute);stroke-width:1.5;stroke-dasharray:4 4}
.route .case{stroke:light-dark(#fff,#0f1420)}
.route .trip{stroke:var(--mute);stroke-width:3;stroke-dasharray:1 7;stroke-linecap:round;fill:none}
.route .fuji{fill:light-dark(#8a97ad,#5f6d88)}
.route text{font:400 12px Inter,system-ui,sans-serif;stroke:none}
.route .pill{fill:var(--bg);stroke:var(--rule);stroke-width:1;filter:drop-shadow(0 1px 2px rgba(0,0,0,.12))}
.route .pn{font-weight:700;font-family:"Zen Kaku Gothic New",Inter,sans-serif;fill:var(--ink)}
.route .ps{font-size:11.5px;fill:var(--mute)}
.route .hl{font-size:12.5px;font-weight:600;fill:var(--mute);paint-order:stroke;stroke:light-dark(#fbf8f1,#262f42);stroke-width:4px;stroke-linejoin:round}
.route .sea-l{font-style:italic;font-size:15px;letter-spacing:.12em;fill:light-dark(#7d96ad,#6d84a6)}
.route .ititle{font:700 15px "Zen Kaku Gothic New",Inter,sans-serif;fill:var(--ink)}
.route .legend rect{fill:var(--bg);stroke:var(--rule);opacity:.94}.route .legend path{fill:none}
.route .lt{font-size:11.5px;font-weight:600;fill:var(--ink)}.route .ls{font-weight:400;fill:var(--mute)}
.node{cursor:pointer}.node .halo{fill:var(--red);opacity:0;transition:opacity .2s}.node.on .halo{opacity:.28}.node:focus-visible{outline:none}.node:focus-visible .halo{opacity:.45}
.node .dot{fill:var(--bg);stroke:var(--ink);stroke-width:3.5}.node.on .dot{stroke:var(--red)}
.node .dot2{fill:var(--bg);stroke:var(--mute);stroke-width:2.5}.node.on .dot2{stroke:var(--red)}
.node.on .pill{stroke:var(--red);stroke-width:2}
@media(prefers-reduced-motion:reduce){.node .halo{transition:none}}
'''
