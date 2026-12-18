import re, pathlib
B = pathlib.Path(__file__).parent
P = B.parent / "index.html"
s = P.read_text()

import sys; sys.path.insert(0, str(B)); from mapsvg import SVG as svg, MAPCSS
s = s[:s.index('<svg class="route"')] + svg + s[s.index("</svg>", s.index('<svg class="route"')) + 6:]
s = s.replace('</div>\n</div></header>', '</div>\n  <p class="note">Drawn on the real geography of central Japan. Tap a stop to jump to its day.</p>\n</div></header>', 1)

days = '''<section class="band" id="days"><div class="wrap">
  <h2>Day by day</h2>
  <p class="note" style="margin-top:-8px">Pick a day, then tap a picture to see each stop. The arrow keys also move between days.</p>
  <div class="strip" id="strip" role="tablist" aria-label="Days"></div>
  <article class="viewer" id="viewer" role="tabpanel">
    <div class="stage"><div class="scene" id="scene"></div><div class="pv" id="pv" role="group" aria-label="Picture style"><button type="button" data-m="photo" aria-pressed="true">Photo</button><button type="button" data-m="draw" aria-pressed="false">Drawing</button></div><p class="cap" id="cap"></p><p class="out" id="out"></p><p class="credit" id="credit"></p></div>
    <div class="info"><div class="vwhen" id="vwhen"></div><h3 id="vt"></h3><div id="vbody"></div>
      <div class="nav"><button id="prev" type="button">← Back</button><button id="next" type="button">Next →</button></div></div>
    <div class="trains" id="trains"></div>
    <div class="sights" id="sights" aria-label="Stops on this day"></div>
  </article>
</div></section>'''
a = s.index('<section class="band" id="days">'); b = s.index("</section>", a) + len("</section>")
s = s[:a] + days + s[b:]

js = (B / "scenes.js").read_text() + "\n" + (B / "photos.js").read_text() + (B / "app.js").read_text()
a = s.index("const C="); b = s.index("const book=")
s = s[:a] + js + "\n" + s[b:]

css = '''
.strip{position:relative;display:flex;gap:10px;overflow-x:auto;padding:4px 2px 12px;scroll-snap-type:x proximity}
.strip button{flex:none;width:150px;scroll-snap-align:start;text-align:left;background:var(--soft);border:2px solid transparent;border-radius:10px;padding:6px;color:var(--ink);font:inherit;cursor:pointer}
.strip button[aria-selected=true]{border-color:var(--red);background:var(--bg)}
.strip svg,.sights svg,.scene svg{width:100%;height:auto;aspect-ratio:5/3;display:block}
.strip svg{border-radius:6px}
.strip b{display:block;font-size:14px;margin-top:6px}
.strip span{display:block;font-size:13px;color:var(--mute);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.viewer{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:20px 32px;margin-top:20px}
@media(max-width:860px){.viewer{grid-template-columns:minmax(0,1fr)}}
.scene svg{border-radius:12px}
.cap{margin:10px 0 0;font-weight:600}.cap span{font-weight:400;color:var(--mute)}
.vwhen{color:var(--mute);font-size:15px;margin-bottom:8px}
.vwhen i{display:inline-block;margin-left:8px;font-style:normal;color:#fff;padding:2px 8px;border-radius:4px;font-size:13px;font-weight:600}
.info h3{font-size:clamp(26px,3vw,34px)}
.nav{display:flex;gap:10px;margin-top:18px;flex-wrap:wrap}
.nav button{min-height:44px;padding:0 18px;border-radius:999px;border:2px solid var(--ind);background:transparent;color:var(--ind);font:600 15px Inter,sans-serif;cursor:pointer}
.nav button:disabled{opacity:.35;cursor:default}
button:focus-visible{outline:3px solid var(--red);outline-offset:2px}
.trains{grid-column:1/-1;background:var(--soft);border-radius:12px;padding:16px 18px}
.trains h4{margin:0 0 10px;font:700 18px "Zen Kaku Gothic New",Inter,sans-serif}
.leg{display:grid;grid-template-columns:150px minmax(0,1fr);gap:14px;padding:10px 0;border-top:1px solid var(--rule)}
.leg .go{font:900 22px/1.1 "Zen Kaku Gothic New",sans-serif;color:var(--ind)}.leg .go span{display:block;font:500 13px Inter,sans-serif;color:var(--mute)}
.leg b{display:block}.leg small{display:block;color:var(--mute);font-size:14px}
.trains .note{margin-top:10px}
@media(max-width:520px){.leg{grid-template-columns:minmax(0,1fr);gap:4px}}
.ph{position:relative}.city{position:absolute;left:10px;top:10px;max-width:calc(100% - 20px);background:rgba(12,14,24,.72);color:#fff;font:700 15px/1.2 "Zen Kaku Gothic New",Inter,sans-serif;padding:5px 12px;border-radius:999px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;pointer-events:none}
.scene .city{left:14px;top:14px;font-size:clamp(16px,2vw,20px);padding:6px 14px}.strip .city{left:5px;top:5px;font-size:13px;padding:2px 8px;color:#fff;width:auto}.sights .city{font-size:13px;padding:3px 10px}
.ph img{width:100%;height:auto;aspect-ratio:5/3;object-fit:cover;display:block;background:var(--soft)}
.scene img{border-radius:12px}.sights .ph img{border-radius:0}
.stage{position:relative}
.pv{position:absolute;right:10px;top:10px;display:flex;background:rgba(12,14,24,.72);border-radius:999px;padding:3px}
.pv[hidden]{display:none}
.pv button{border:0;background:transparent;color:#fff;font:600 13px Inter,sans-serif;padding:6px 12px;border-radius:999px;cursor:pointer;min-height:32px}
.pv button[aria-pressed=true]{background:#fff;color:#16181d}
.out{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0 0}
.out a{color:var(--ind);font-weight:600;text-decoration:none;padding:8px 14px;border-radius:999px;background:var(--soft);min-height:36px}
.out a:hover{text-decoration:underline}
.credits{margin-top:28px;font-size:14px;color:var(--mute)}.credits summary{cursor:pointer;font-weight:600;color:var(--ink);min-height:32px}.credits ul{columns:2 320px;padding-left:18px}.credits li{margin:3px 0;break-inside:avoid}.credits a{color:inherit}
.credit{font-size:12px;color:var(--mute);margin:8px 0 0}.credit a{color:inherit}
.sights{grid-column:1/-1;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,280px),1fr));gap:16px}
.sights .ph img{aspect-ratio:4/3}.sights .ph svg{aspect-ratio:4/3}
.sights button{text-align:left;padding:0;border:2px solid var(--rule);border-radius:10px;background:var(--bg);color:var(--ink);font:inherit;cursor:pointer;overflow:hidden}
.sights button[aria-pressed=true]{border-color:var(--red)}
.sights div{padding:12px 14px}.sights b{display:block;font-size:17px}
.sights small{display:block;color:var(--mute);font-size:13px;margin:2px 0 4px}.sights i{font-style:normal;font-size:13px;color:var(--ind);font-weight:600}
'''
s = s.replace("</style>", css + MAPCSS + "</style>", 1)
s = s.replace('Looks like an illustrated rail route map above a stack of day cards, in white, indigo and torii red.',
              'Looks like a rail route drawn over a map of central Japan, above a day picker where every stop has its own illustration and travel days list train times and when to leave.')
s = s.replace("svg.route{width:100%;height:auto;display:block;margin-top:20px;max-height:58vh}",
              "svg.route{width:100%;height:auto;display:block;margin-top:20px;max-height:70vh}")
P.write_text(s)
print("ok", len(s))
