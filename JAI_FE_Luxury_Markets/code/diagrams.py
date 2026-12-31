# -*- coding: utf-8 -*-
"""Draws the two diagrams of the article (Exhibits 1 and 12) as SVG files.

Every dollar amount and percentage is read from results/numbers.json, which replicate.ipynb writes.
Run the notebook first, then:  python diagrams.py
The SVG files need only the Python standard library. PNG and PDF copies are written too if Playwright and Chromium are installed."""
import io, json, math, sys
from pathlib import Path
from html import escape

HERE = Path(__file__).resolve().parent
RES = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "results"
N = json.loads((RES / "numbers.json").read_text(encoding="utf-8"))

# ---------------------------------------------------------------- numbers used in the diagrams
usd = lambda v: f"${v + 1e-9:,.0f}"
pct = lambda v, d=0: f"{100 * v + 1e-9:.{d}f}%"
COST = N["L"]                                   # cost of access
BOUTIQUE = N["all_in"] - N["L"]                 # boutique price with sales tax
AUCTION = BOUTIQUE + N["S_auction"]             # auction price with sales tax
DEALER = BOUTIQUE + N["S_dealer"]               # dealer price with sales tax
CHANCE = (N["ex_gain"] + N["ex_L"]) / N["S_auction"]    # the client's chance of an offer in the worked example
assert abs((AUCTION - BOUTIQUE - COST) - N["certain_gain_auction"]) < 1e-6
assert abs(COST / (AUCTION - BOUTIQUE) - N["p_auction"]) < 1e-9 and abs(COST / (DEALER - BOUTIQUE) - N["p_dealer"]) < 1e-9

# ---------------------------------------------------------------- drawing helpers. 200 units = 1 inch, so 1 point = 2.78 units
SANS = "Inter, Arial, Helvetica, sans-serif"
SERIF = "Lora, Georgia, 'Times New Roman', serif"
INK, SOFT, MUTE, LINE = "#1C2331", "#3F4A5A", "#5C6776", "#C9D0D8"
GREEN, GREEN_D, GREEN_L, GREEN_BG = "#1F6B4A", "#164E36", "#A9D3BC", "#EAF4EE"
ORANGE, ORANGE_T, ORANGE_L, ORANGE_BG = "#D2570A", "#A84405", "#F3BC97", "#FDF2E9"
BLUE, BLUE_L, BLUE_BG = "#1F5FA8", "#AFC9E8", "#EDF3FB"
PURPLE, PURPLE_D, PURPLE_BG = "#6B2F83", "#3D1A52", "#F4EDF7"
RED, RED_BG = "#9C3325", "#F6E3E0"
PT = 200 / 72
SCALE = 2.5                                     # PNG resolution: 200 units per inch x 2.5 = 500 dots per inch

class Svg:
    def __init__(s, w, h, title, desc):
        s.w, s.h, s.o, s.title, s.desc = w, h, [], title, desc
    def add(s, x): s.o.append(x)
    def text(s, x, y, t, pt=8, w=400, c=INK, a="start", i=False, f=SANS, ls=0, raw=False):
        s.add(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{f}" font-size="{pt * PT:.2f}" font-weight="{w}" fill="{c}" text-anchor="{a}"'
              + (' font-style="italic"' if i else "") + (f' letter-spacing="{ls}"' if ls else "") + f'>{t if raw else escape(t)}</text>')
    def lines(s, x, y, ts, pt=8, lead=1.32, **k):
        for n, t in enumerate(ts): s.text(x, y + n * pt * PT * lead, t, pt, **k)
    def rect(s, x, y, w, h, r=0, fill="#fff", stroke="none", sw=1.5, extra=""):
        s.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')
    def card(s, x, y, w, h, r=14, fill="#fff", stroke="#D9E0E6", bar=None):
        s.rect(x, y, w, h, r, fill, stroke, 1.4, 'filter="url(#shadow)"')
        if bar: s.add(f'<path d="M{x + r} {y} H{x + 8} A8 8 0 0 0 {x} {y + 8} V{y + h - 8} A8 8 0 0 0 {x + 8} {y + h} H{x + 9} V{y} Z" fill="{bar}"/>')
    def path(s, d, stroke=INK, sw=3, fill="none", extra=""): s.add(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" {extra}/>')
    def ribbon(s, x0, a0, b0, x1, a1, b1, fill, op=1):
        m = (x0 + x1) / 2
        s.add(f'<path d="M{x0} {a0} C{m} {a0} {m} {a1} {x1} {a1} L{x1} {b1} C{m} {b1} {m} {b0} {x0} {b0} Z" fill="{fill}" opacity="{op}"/>')
    def icon(s, name, x, y, size): s.add(f'<use href="#{name}" x="0" y="0" width="100" height="100" transform="translate({x:.1f} {y:.1f}) scale({size / 100:.4f})"/>')
    def panel(s, x, y, letter, title, c=INK):
        s.rect(x, y - 23, 30, 30, 6, c); s.text(x + 15, y, letter, 8.5, 700, "#fff", "middle"); s.text(x + 42, y, title, 10, 700, INK)
    def out(s):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-3 -6 {s.w + 6} {s.h + 6}" width="{s.w + 6}" height="{s.h + 6}" role="img"><title>{escape(s.title)}</title><desc>{escape(s.desc)}</desc>'
                + DEFS + f'<rect x="-3" y="-6" width="{s.w + 6}" height="{s.h + 6}" fill="#fff"/>' + "\n".join(s.o) + "</svg>")

def grad(i, c0, c1, x2=0, y2=1): return f'<linearGradient id="{i}" x1="0" y1="0" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{c0}"/><stop offset="1" stop-color="{c1}"/></linearGradient>'
def marker(i, c): return f'<marker id="{i}" viewBox="0 0 10 10" refX="8.2" refY="5" markerWidth="5.2" markerHeight="5.2" orient="auto-start-reverse"><path d="M0.6 0.9 L9 5 L0.6 9.1 L2.6 5 Z" fill="{c}"/></marker>'

fringe = "".join(f'<path d="M{17 + 4.4 * k:.1f} {76.5 + 4.6 * (1 - ((k - 7.5) / 7.5) ** 2):.1f} l{(k - 7.5) * 0.18:.1f} 11" stroke="#7B2B40" stroke-width="1.9" stroke-linecap="round"/>' for k in range(16))
rays = "".join(f'<path d="M50 50 L50 31" stroke="#134F52" stroke-width="2.2" stroke-linecap="round" transform="rotate({45 * k} 50 50)"/>' for k in range(8))
corner = "".join(f'<circle cx="{x}" cy="{y}" r="3.1" fill="#134F52"/>' for x in (32.5, 67.5) for y in (32.5, 67.5))
dots = "".join(f'<circle cx="{26.5 + 5.9 * k:.1f}" cy="{y}" r="1.1" fill="#C06A2B"/><circle cx="{y}" cy="{26.5 + 5.9 * k:.1f}" r="1.1" fill="#C06A2B"/>' for k in range(9) for y in (22.8, 77.2))
awning = "".join(f'<path d="M{8 + 14 * k} 24 h14 v17 a7 7 0 0 1 -14 0 Z" fill="{"#1F6B4A" if k % 2 == 0 else "#F3F8F5"}" stroke="#164E36" stroke-width="1.1"/>' for k in range(6))
ticks = "".join(f'<path d="M50 18 v{7 if k % 3 == 0 else 4}" stroke="#5C6776" stroke-width="{2.6 if k % 3 == 0 else 1.6}" stroke-linecap="round" transform="rotate({30 * k} 50 50)"/>' for k in range(12))
bangle = "".join(f'<path d="M{x} {y} l4.6 5 l-4.6 5 l-4.6 -5 Z" fill="#F2D48B"/>' for x, y in ((50, 68), (34, 66.3), (66, 66.3), (20.5, 61.4), (79.5, 61.4)))
DEFS = "<defs>" + '<pattern id="hatch" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="9" height="9" fill="#F7D0B6"/><rect width="3.2" height="9" fill="#EDAE84"/></pattern>' + '<filter id="shadow" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="3" stdDeviation="5" flood-color="#1C2331" flood-opacity="0.13"/></filter>' + \
    grad("gLane1", "#E3F0E8", "#F5FAF7", 1, 0.25) + grad("gLane2", "#FCEBDD", "#FEF8F3", 1, 0.25) + grad("gCost", "#23785A", "#154B35", 0.5, 1) + grad("gRib", "#1F6B4A", "#5FA583", 1, 0) + grad("gRibL", "#86BFA0", "#C6E1D2", 1, 0) + \
    grad("gShawl", "#BD5266", "#832E45", 0.3, 1) + grad("gScarfO", "#1A7476", "#0F4A4D", 1, 1) + grad("gScarfI", "#EFC57B", "#DB9A48", 1, 1) + grad("gEnamel", "#3E78B8", "#1B3F70", 0, 1) + grad("gEnamelB", "#16345E", "#24528C", 0, 1) + \
    grad("gBag", "#A98A74", "#6E5343", 0.4, 1) + grad("gBagTop", "#C2A690", "#93735E", 0, 1) + grad("gWood", "#B5764A", "#74421F", 0, 1) + grad("gGold", "#F3DC9C", "#BE933A", 0, 1) + grad("gWall", "#FFFFFF", "#E9EFEB") + grad("gFace", "#FFFFFF", "#E8ECF1") + \
    grad("gTag", "#4A84C6", "#1F4F8C", 0.6, 1) + grad("gPaper", "#FFFFFF", "#EEF1F5") + grad("gCalc", "#7E4697", "#4A1F60", 0.4, 1) + grad("gInk", "#33405A", "#1C2331", 0.4, 1) + \
    "".join(marker(i, c) for i, c in (("aG", GREEN), ("aO", ORANGE_T), ("aI", INK), ("aM", MUTE), ("aP", PURPLE), ("aR", RED))) + f'''
<symbol id="shawl" viewBox="0 0 100 100"><path d="M23 13 C35 7 65 7 77 13 L84 77 C66 84 34 84 16 77 Z" fill="url(#gShawl)"/>
 <path d="M36 9.5 C35 34 31.5 58 28 80" stroke="#fff" stroke-opacity=".30" stroke-width="6" fill="none"/><path d="M53 8.6 C53.5 32 53 60 51.5 82" stroke="#3A0F1C" stroke-opacity=".22" stroke-width="5" fill="none"/><path d="M68 10 C70 34 73 58 75 79.5" stroke="#fff" stroke-opacity=".20" stroke-width="5" fill="none"/>
 <path d="M18.4 57 C36 64.5 64 64.5 81.7 57" stroke="#F2D48B" stroke-width="3.4" fill="none"/><path d="M17.6 64 C36 71.5 64 71.5 82.5 64" stroke="#F2D48B" stroke-width="1.4" fill="none"/><path d="M20.6 28 C38 33.5 62 33.5 79.2 28" stroke="#F2D48B" stroke-width="1.4" fill="none" opacity=".75"/>{fringe}</symbol>
<symbol id="scarf" viewBox="0 0 100 100"><g transform="rotate(45 50 50)"><rect x="17" y="17" width="66" height="66" rx="3" fill="url(#gScarfO)"/><rect x="20.4" y="20.4" width="59.2" height="59.2" rx="1.5" fill="#FBF1E0"/>{dots}<rect x="25.4" y="25.4" width="49.2" height="49.2" fill="url(#gScarfI)"/>
 <circle cx="50" cy="50" r="19.5" fill="#FBF1E0"/><circle cx="50" cy="50" r="19.5" fill="none" stroke="#134F52" stroke-width="2.2"/>{rays}<circle cx="50" cy="50" r="7.6" fill="#BD5266" stroke="#FBF1E0" stroke-width="2"/>{corner}</g>
 <path d="M50 3.4 L96.6 50 L50 96.6 C58 70 58 30 50 3.4 Z" fill="#0B2526" opacity=".13"/><path d="M50 3.4 C42 30 42 70 50 96.6 L41 87.6 C35 64 35 36 41 12.4 Z" fill="#fff" opacity=".20"/></symbol>
<symbol id="bracelet" viewBox="0 0 100 100"><path d="M7 42 A43 23 0 0 1 93 42 L93 55 A43 23 0 0 0 7 55 Z" fill="url(#gEnamelB)"/><path d="M7 42 A43 23 0 0 1 93 42" stroke="url(#gGold)" stroke-width="3.2" fill="none"/><path d="M7 55 A43 23 0 0 1 93 55" stroke="#C9A24B" stroke-width="1.6" fill="none"/>
 <path d="M7 42 A43 23 0 0 0 93 42 L93 58 A43 23 0 0 1 7 58 Z" fill="url(#gEnamel)"/>{bangle}<path d="M7 42 A43 23 0 0 0 93 42" stroke="url(#gGold)" stroke-width="3.4" fill="none"/><path d="M7 58 A43 23 0 0 0 93 58" stroke="url(#gGold)" stroke-width="3.4" fill="none"/><path d="M13 51 A41 21 0 0 0 30 63" stroke="#fff" stroke-opacity=".55" stroke-width="2.6" fill="none" stroke-linecap="round"/></symbol>
<symbol id="bag" viewBox="0 0 100 100"><ellipse cx="50" cy="94" rx="37" ry="4" fill="#1C2331" opacity=".16"/><path d="M31 40 C29 6 71 6 69 40" fill="none" stroke="#5A4335" stroke-width="5.4" stroke-linecap="round"/><path d="M31 38 C30 9 70 9 69 38" fill="none" stroke="#B4957E" stroke-width="1.5" opacity=".8"/>
 <path d="M20 45 C22 38 78 38 80 45 C90 60 93 78 88 87 C86 92 80 93 74 93 L26 93 C20 93 14 92 12 87 C7 78 10 60 20 45 Z" fill="url(#gBag)"/><path d="M20 45 C22 38 78 38 80 45 C83 51 85 56 86 61 C62 70 38 70 14 61 C15 56 17 51 20 45 Z" fill="url(#gBagTop)"/>
 <path d="M14 61 C38 70 62 70 86 61" fill="none" stroke="#543C2F" stroke-width="1.4" opacity=".7"/><path d="M17.2 83 C24 88.5 76 88.5 82.8 83" fill="none" stroke="#EBD9C9" stroke-width="1.1" stroke-dasharray="2.6 2.2" opacity=".75"/><rect x="21" y="39.2" width="58" height="4" rx="2" fill="url(#gGold)"/><circle cx="50" cy="66.6" r="4.6" fill="url(#gGold)" stroke="#8A6A25" stroke-width="1"/></symbol>
<symbol id="shop" viewBox="0 0 100 100"><rect x="13" y="30" width="74" height="59" fill="url(#gWall)" stroke="#164E36" stroke-width="1.8"/><rect x="9" y="12" width="82" height="12.5" rx="2.5" fill="#164E36"/><rect x="33" y="16.4" width="34" height="3.4" rx="1.7" fill="#E7D3A0"/>{awning}
 <rect x="20" y="55" width="32" height="24" rx="1.5" fill="#D9ECE2" stroke="#164E36" stroke-width="1.6"/><g transform="translate(26.5 57.5) scale(.19)"><path d="M31 40 C29 6 71 6 69 40" fill="none" stroke="#6E5343" stroke-width="8"/><path d="M20 42 H80 L90 92 H10 Z" fill="#8F6F5B"/></g><path d="M23.5 75.5 L33 58" stroke="#fff" stroke-width="2.2" opacity=".75"/>
 <rect x="60" y="53" width="19" height="36" rx="1.5" fill="#1F6B4A" stroke="#164E36" stroke-width="1.6"/><rect x="63.5" y="57" width="12" height="17" rx="1" fill="#D9ECE2"/><circle cx="75" cy="79" r="1.5" fill="#E7D3A0"/><rect x="8" y="89" width="84" height="5" rx="1.5" fill="#164E36"/></symbol>
<symbol id="gavel" viewBox="0 0 100 100"><rect x="10" y="84" width="50" height="9" rx="3" fill="url(#gWood)"/><rect x="16" y="79" width="38" height="6" rx="2.5" fill="#8E5630"/><g transform="rotate(-42 46 42)"><rect x="42" y="44" width="8.4" height="55" rx="4" fill="url(#gWood)" transform="rotate(-4 46 44)"/><rect x="21" y="20" width="50" height="27" rx="4" fill="url(#gWood)"/><rect x="17" y="16.5" width="9" height="34" rx="3" fill="#74421F"/><rect x="66" y="16.5" width="9" height="34" rx="3" fill="#74421F"/><rect x="31" y="20" width="4" height="27" fill="url(#gGold)"/><rect x="57" y="20" width="4" height="27" fill="url(#gGold)"/><rect x="24" y="23" width="44" height="4" rx="2" fill="#fff" opacity=".28"/></g></symbol>
<symbol id="clock" viewBox="0 0 100 100"><circle cx="50" cy="50" r="42" fill="url(#gFace)" stroke="#33405A" stroke-width="4.2"/>{ticks}<path d="M50 50 L50 26" stroke="#1C2331" stroke-width="4" stroke-linecap="round"/><path d="M50 50 L66 60" stroke="#1C2331" stroke-width="4.6" stroke-linecap="round"/><path d="M50 50 L50 74" stroke="#D2570A" stroke-width="1.8" stroke-linecap="round"/><circle cx="50" cy="50" r="4.2" fill="#D2570A"/></symbol>
<symbol id="tag" viewBox="0 0 100 100"><path d="M52 10 L84 10 Q90 10 90 16 L90 48 L48 90 Q43 95 38 90 L10 62 Q5 57 10 52 Z" fill="url(#gTag)"/><path d="M53 16 L82 16 Q84 16 84 18 L84 46 L46 84" fill="none" stroke="#fff" stroke-opacity=".45" stroke-width="1.8" stroke-dasharray="3 2.6"/><circle cx="74" cy="26" r="6" fill="#fff"/><path d="M74 26 C82 6 96 8 95 22" fill="none" stroke="#5C6776" stroke-width="2.4"/><text x="43" y="67" font-family="{SANS}" font-size="36" font-weight="700" fill="#fff" text-anchor="middle">$</text></symbol>
<symbol id="list" viewBox="0 0 100 100"><path d="M20 8 H66 L82 24 V92 H20 Z" fill="url(#gPaper)" stroke="#33405A" stroke-width="2.4"/><path d="M66 8 V24 H82" fill="#D5DCE4" stroke="#33405A" stroke-width="2.4"/><g stroke-linecap="round" fill="none"><path d="M42 40 H72 M42 57 H72 M42 74 H64" stroke="#8A95A3" stroke-width="4"/><path d="M27 40 l4 4.4 l7 -9 M27 57 l4 4.4 l7 -9" stroke="#1F6B4A" stroke-width="3.8" stroke-linejoin="round"/><circle cx="32" cy="74" r="4" stroke="#8A95A3" stroke-width="2.4"/></g></symbol>
<symbol id="calc" viewBox="0 0 100 100"><rect x="12" y="8" width="76" height="84" rx="12" fill="url(#gCalc)"/><rect x="20" y="16" width="60" height="68" rx="7" fill="#fff" opacity=".10"/><path d="M30 50 H70" stroke="#fff" stroke-width="4" stroke-linecap="round"/><text x="50" y="42" font-family="{SERIF}" font-style="italic" font-size="30" font-weight="600" fill="#fff" text-anchor="middle">L</text><text x="50" y="79" font-family="{SERIF}" font-style="italic" font-size="30" font-weight="600" fill="#fff" text-anchor="middle">S</text></symbol>
<symbol id="gauge" viewBox="0 0 100 100"><path d="M10 72 A40 40 0 0 1 61.6 33.8" fill="none" stroke="#E3B9B1" stroke-width="12"/><path d="M64.4 34.8 A40 40 0 0 1 90 72" fill="none" stroke="#1F6B4A" stroke-width="12"/><path d="M50 72 L72 46" stroke="#1C2331" stroke-width="5" stroke-linecap="round"/><circle cx="50" cy="72" r="7" fill="#1C2331"/><circle cx="50" cy="72" r="2.6" fill="#fff"/><path d="M10 84 H90" stroke="#C9D0D8" stroke-width="3" stroke-linecap="round"/></symbol>
</defs>'''

# ================================================================ Exhibit 1: two routes to the same bag
def exhibit_1():
    s = Svg(1300, 984, "Two routes to the same bag", "Flow diagram of the boutique route and the market route, the cost of each outcome, and the break-even probability")
    s.panel(0, 24, "A", "What the buyer does")
    s.text(1298, 23, "Italics: the matching term in structured finance", 7.6, 400, MUTE, "end", True, SERIF)
    for x0, x1, lab in ((0, 292, "TODAY"), (292, 850, "SIX-MONTH WAIT"), (850, 1300, "END OF THE WAIT")):       # time axis
        tip = 14; d = f"M{x0 + 3} 44 H{x1 - tip} L{x1} 60 L{x1 - tip} 76 H{x0 + 3}" + (f" L{x0 + tip + 3} 60 Z" if x0 else " Z")
        s.add(f'<path d="{d}" fill="#E9EDF1"/>'); s.text((x0 + x1) / 2 + (4 if x0 else -4), 67.3, lab, 7.5, 600, SOFT, "middle", ls=1.6)
    s.rect(0, 90, 1300, 350, 18, "url(#gLane1)", "#BCD8C8"); s.rect(0, 454, 1300, 154, 18, "url(#gLane2)", "#F0CDB0")
    s.text(22, 125, "Boutique route", 11, 700, GREEN_D); s.text(258, 125, "Buy other goods first, then hope that the bag is offered", 8.4, 400, SOFT)
    s.text(22, 489, "Market route", 11, 700, ORANGE_T); s.text(230, 489, "Skip the other goods and pay the market price", 8.4, 400, SOFT)
    # ribbons: widths in proportion to dollars (total paid = resale value + cost of access)
    back = N["basket_resale"]; total = COST + back; k = 132 / total; a = 214
    s.ribbon(266, a, a + back * k - 2, 318, 176, 174 + back * k, "url(#gRibL)"); s.ribbon(266, a + back * k + 2, a + 132, 318, 298, 296 + COST * k, "url(#gRib)", 0.88)
    # basket
    s.card(18, 146, 250, 280, bar=GREEN)
    for name, x, y, size, n in (("shawl", 38, 158, 70, 2), ("scarf", 109, 155, 76, 3), ("bracelet", 187, 161, 70, 6)): s.icon(name, x, y, size); s.text(x + size / 2, 252, f"\u00d7 {n}", 7.8, 600, SOFT, "middle")
    s.text(38, 287, "Buys other goods", 9, 700); s.text(38, 329, usd(N["A"]), 15.5, 700, GREEN_D)
    s.lines(38, 358, [f"{usd(total)} with tax,", "financing, and waiting"], 7.6, 1.2, c=SOFT); s.text(38, 413, "asset pool", 8.2, 400, MUTE, "start", True, SERIF)
    # resale and cost of access
    s.card(318, 146, 240, 110); s.text(336, 177, "Resells them for", 9, 700); s.text(336, 214, usd(back), 13, 700, GREEN); s.text(336, 242, "liquidation proceeds", 8.2, 400, MUTE, "start", True, SERIF)
    s.rect(318, 274, 240, 152, 14, "url(#gCost)", "none", 0, 'filter="url(#shadow)"'); s.text(336, 307, "Cost of access", 9, 700, "#fff"); s.text(336, 361, usd(COST), 19, 700, "#fff"); s.text(336, 397, f"= {usd(total)} \u2212 {usd(back)}", 7.8, 400, "#E4F1EA")
    # offer node
    s.path("M560 306 H600", GREEN, 4.4, extra='marker-end="url(#aG)"')
    s.path("M710 268 C776 248 812 203 896 203", GREEN, 4.4, extra='marker-end="url(#aG)"'); s.path("M710 318 C772 342 816 366 896 366", MUTE, 3.8, extra='stroke-dasharray="9 8" marker-end="url(#aM)"')
    s.add('<circle cx="664" cy="292" r="55" fill="#fff" stroke="#1F6B4A" stroke-width="4.6" filter="url(#shadow)"/>'); s.icon("shop", 627, 254, 74)
    s.lines(664, 374, ["Is the bag", "offered?"], 8.8, 1.08, w=700, a="middle"); s.text(664, 426, "contingent payoff", 8.2, 400, MUTE, "middle", True, SERIF)
    s.text(778, 206, 'Yes (<tspan font-style="italic">p</tspan>)', 8.8, 700, GREEN_D, "middle", raw=True); s.text(806, 392, 'No (1 \u2212 <tspan font-style="italic">p</tspan>)', 8.8, 700, SOFT, "middle", raw=True)
    def pay(y, title, v, c, bar, sub):
        s.card(904, y, 208, 114, bar=bar); s.text(924, y + 32, title, 9, 700); s.text(924, y + 72, usd(v), 15, 700, c); s.text(924, y + 99, sub, 7.6, 400, SOFT)
    pay(146, "Boutique price", BOUTIQUE, GREEN_D, GREEN, "with sales tax"); pay(308, "Market price", AUCTION, ORANGE_T, ORANGE, "auction, with tax"); pay(474, "Market price", AUCTION, ORANGE_T, ORANGE, "auction, with tax")
    # market route
    s.path("M36 552 H606", ORANGE, 4); s.add(f'<circle cx="34" cy="552" r="8" fill="#fff" stroke="{ORANGE}" stroke-width="4"/>'); s.path("M714 552 H896", ORANGE, 4.4, extra='marker-end="url(#aO)"')
    s.add('<circle cx="664" cy="548" r="49" fill="#fff" stroke="#D2570A" stroke-width="4.4" filter="url(#shadow)"/>'); s.icon("gavel", 632, 512, 72)
    s.add('<circle cx="352" cy="552" r="33" fill="#FDF3EB"/>'); s.icon("clock", 322, 522, 60)
    s.text(50, 538, "Buys nothing today", 8.4, 600, INK); s.text(394, 538, "Waits six months", 8.4, 600, INK); s.text(804, 538, "Certain", 8.8, 700, ORANGE_T, "middle")
    # same bag
    s.path("M1112 203 C1142 203 1126 326 1157 326", GREEN, 4.4, extra='marker-end="url(#aG)"'); s.path("M1112 366 H1157", MUTE, 3.8, extra='stroke-dasharray="9 8" marker-end="url(#aM)"'); s.path("M1112 531 C1142 531 1126 406 1157 406", ORANGE, 4.4, extra='marker-end="url(#aO)"')
    s.card(1164, 266, 130, 200, 16); s.icon("bag", 1176, 277, 106); s.lines(1229, 418, ["Same bag,", "same date"], 7.6, 1.25, w=700, a="middle")
    # ---------------------------------------------------------- B: outcomes, to scale
    y0 = 652; s.panel(0, y0, "B", "What she pays in each case")
    lx = 0
    for c, lab in (("url(#gCost)", "Cost of access"), (GREEN_L, "Boutique price"), ("url(#hatch)", "Market price")): s.rect(lx, y0 + 25, 20, 20, 4, c); s.text(lx + 28, y0 + 42, lab, 7.8, 400, SOFT); lx += 196
    x0, k = 214, 482 / (COST + AUCTION); X = lambda v: x0 + v * k
    rows = [("Market route", None, [(AUCTION, "url(#hatch)", INK)]), ("Boutique route,", "bag offered", [(COST, "url(#gCost)", "#fff"), (BOUTIQUE, GREEN_L, INK)]), ("Boutique route,", "no offer", [(COST, "url(#gCost)", "#fff"), (AUCTION, "url(#hatch)", INK)])]
    top, step, h = y0 + 72, 78, 44
    for r, (l1, l2, seg) in enumerate(rows):
        y = top + r * step
        if l2: s.text(x0 - 14, y + 18, l1, 8.4, 700, INK, "end"); s.text(x0 - 14, y + 42, l2, 8.4, 400, SOFT, "end")
        else: s.text(x0 - 14, y + 30, l1, 8.4, 700, INK, "end")
        v0 = 0
        for v, c, tc in seg:
            s.rect(X(v0), y, v * k - 2, h, 4, c); xm = X((COST + AUCTION) / 2 if r == 2 and v0 else v0 + v / 2)
            if "hatch" in c: s.rect(xm - 56, y + 9, 112, 27, 5, "#FBE6D8")
            s.text(xm, y + 30, usd(v), 8.8, 700, tc, "middle"); v0 += v
    s.path(f"M{X(AUCTION):.1f} {top - 10} V{top + 2 * step + h + 12}", ORANGE_T, 2.2, extra='stroke-dasharray="5 6"')
    y1 = top + step; s.path(f"M{X(AUCTION) - 3:.1f} {y1 + 22} H{X(AUCTION - N['certain_gain_auction']) + 5:.1f}", GREEN, 3.4, extra='marker-end="url(#aG)"')
    s.text(X(AUCTION) + 14, y1 + 19, f"{usd(N['certain_gain_auction'])} less", 9, 700, GREEN_D); s.text(X(AUCTION) + 14, y1 + 42, "than the market", 7.8, 400, SOFT)
    y2 = y1 + step; s.path(f"M{X(AUCTION) + 3:.1f} {y2 + h + 14} H{X(AUCTION + COST) - 4:.1f}", RED, 3.4, extra='marker-end="url(#aR)"'); s.text(X(AUCTION) + 14, y2 + h + 42, f"{usd(COST)} more", 9, 700, RED)
    # ---------------------------------------------------------- C: break-even probability
    gx, gw = 800, 494; s.panel(gx, y0, "C", "How likely must an offer be?"); s.text(gx, y0 + 42, "Cost of access \u00f7 saving on the bag", 7.8, 400, SOFT)
    for r, (lab, S, p, c, ct) in enumerate((("Against the auction price", N["S_auction"], N["p_auction"], ORANGE, ORANGE_T), ("Against the dealer price", N["S_dealer"], N["p_dealer"], BLUE, BLUE))):
        y = y0 + 90 + r * 126; yb = y + 16; xb = gx + gw * p
        s.text(gx, y, lab, 8.3, 700, ct); s.text(gx + gw, y, f"{usd(COST)} \u00f7 {usd(S)}", 8, 400, SOFT, "end")
        s.rect(gx, yb, gw, 34, 6, RED_BG); s.add(f'<path d="M{xb:.1f} {yb} H{gx + gw - 6} a6 6 0 0 1 6 6 v22 a6 6 0 0 1 -6 6 H{xb:.1f} Z" fill="{GREEN_L}"/>'); s.rect(gx, yb, gw, 34, 6, "none", "#B8C2CC", 1.6)
        s.text(gx + 14, yb + 24, "does not pay", 7.8, 400, "#6E2419"); s.text(gx + gw - 12, yb + 24, "pays", 7.8, 700, GREEN_D, "end")
        s.path(f"M{xb:.1f} {yb - 6} V{yb + 40}", c, 4.6); s.text(xb, yb + 70, pct(p), 11.5, 700, ct, "middle")
        s.text(gx, yb + 57, "0%", 7.6, 400, MUTE); s.text(gx + gw, yb + 57, "100%", 7.6, 400, MUTE, "end")
    return s

# ================================================================ Exhibit 12: four steps before the first purchase
def exhibit_12():
    s = Svg(1300, 944, "Four steps before the first purchase", "Flow diagram of the four steps an adviser takes, with a worked example below each step and a probability scale")
    s.panel(0, 24, "A", "What the adviser does")
    y, h, w, gap = 50, 448, 301, 32
    steps = [("Price the bag", ("gavel", "tag"), ORANGE, ORANGE_T, ORANGE_BG, "COLLECT", [["Recent auction results", "for the same size,", "leather, and color"], ["A written dealer quote,", "with its expiry date and", "delivered cost"], ["The boutique price list"]], "Saving on the bag"),
             ("Cost the basket", ("scarf", "list"), GREEN, GREEN_D, GREEN_BG, "COLLECT", [["Receipts and planned", "purchases"], ["Items she wants anyway"], ["Net offers for the rest,", "after all fees"], ["Her tax, financing, and", "waiting costs"]], "Cost of access"),
             ("Find break-even", ("calc",), PURPLE, PURPLE, PURPLE_BG, "COMPUTE", [["Cost of access \u00f7 saving", "on the bag"], ["The rise in her chance", "that the next purchase", "must bring"], ["The largest basket that", "breaks even"]], "Break-even probability"),
             ("Decide", ("gauge",), "#33405A", INK, "#EEF1F6", "COMPARE", [["Her chance of an offer,", "from records of past", "requests and refusals"], ["Above break-even: buy,", "then test the next item"], ["Below it, or at the limit:", "stop"]], "Buy or stop")]
    for n, (title, ics, c, ct, bg, head, items, res) in enumerate(steps):
        x = n * (w + gap)
        s.card(x, y, w, h, 16); s.add(f'<path d="M{x} {y + 122} V{y + 16} a16 16 0 0 1 16 -16 H{x + w - 16} a16 16 0 0 1 16 16 V{y + 122} Z" fill="{bg}"/>')
        s.add(f'<circle cx="{x + 40}" cy="{y + 43}" r="21" fill="{c}"/>'); s.text(x + 40, y + 53, str(n + 1), 10, 700, "#fff", "middle"); s.text(x + 19, y + 104, title, 10.2, 700, ct)
        for m, ic in enumerate(reversed(ics)): s.icon(ic, x + w - 76 - 68 * m, y + 12, 60)
        s.text(x + 20, y + 153, head, 7.5, 600, MUTE, ls=1.8); yy = y + 183
        for it in items:
            s.add(f'<circle cx="{x + 25}" cy="{yy - 7}" r="4.2" fill="{c}"/>'); s.lines(x + 39, yy, it, 7.8, 1.2, c=INK); yy += len(it) * 7.8 * PT * 1.2 + 8
        s.add(f'<path d="M{x} {y + h - 50} H{x + w} V{y + h - 16} a16 16 0 0 1 -16 16 H{x + 16} a16 16 0 0 1 -16 -16 Z" fill="{c if n else ORANGE_T}"/>'); s.text(x + w / 2, y + h - 17, res, 8.8, 700, "#fff", "middle")
        if n < 3: s.add(f'<path d="M{x + w + 9} {y + h - 42} l13 17 l-13 17" fill="none" stroke="{c}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>')
    xl, xr, yb = w + gap + w / 2, 3 * (w + gap) + w / 2, y + h                      # loop from step 4 back to step 2
    s.path(f"M{xr} {yb + 5} V{yb + 20} a14 14 0 0 1 -14 14 H{xl + 14} a14 14 0 0 1 -14 -14 V{yb + 11}", MUTE, 3.4, extra='stroke-dasharray="9 8" marker-end="url(#aM)"')
    s.rect((xl + xr) / 2 - 280, yb + 18, 560, 32, 16, "#fff"); s.text((xl + xr) / 2, yb + 42, "Repeat for the next item or a new market price", 7.8, 600, SOFT, "middle")
    # ---------------------------------------------------------- worked example
    y0 = 588; s.panel(0, y0, "B", "Worked example: a client who wants the two shawls anyway")
    ex = [(usd(N["S_auction"]), ["saved if the bag is offered,", "at the auction price"], ORANGE_T), (usd(N["ex_L"]), [f"down from {usd(N['L'])}: the", "shawls drop out"], GREEN_D), (pct(N["ex_p"]), [f"{usd(N['ex_L'])} \u00f7 {usd(N['S_auction'])}:", "the break-even probability"], PURPLE), (pct(CHANCE), ["her chance of an offer:", f"above {pct(N['ex_p'])}, so she buys"], INK)]
    for n, (big, sub, c) in enumerate(ex):
        x, yt = n * (w + gap), y0 + 24
        s.rect(x, yt, w, 124, 12, "#F8F9FB", "#DDE3E9"); s.add(f'<path d="M{x} {yt + 12} a12 12 0 0 1 12 -12 H{x + w - 12} a12 12 0 0 1 12 12 a12 6 0 0 0 -12 -5 H{x + 12} a12 6 0 0 0 -12 5 Z" fill="{c}"/>')
        s.text(x + 20, yt + 52, big, 16, 700, c); s.lines(x + 20, yt + 81, sub, 7.8, 1.2, c=SOFT)
    # probability scale: her chance against the break-even probability before and after one more purchase
    p0, p1, q = N["ex_p"], N["ex_p_next"], CHANCE
    assert p0 < q < p1, "The worked example needs a chance of an offer between the two break-even probabilities."
    lo, hi, xa, xb = math.floor(100 * p0 - 2) / 100, math.ceil(100 * p1 + 2.5) / 100, 30, 1270; X = lambda v: xa + (v - lo) / (hi - lo) * (xb - xa); ya = 858
    s.rect(xa, ya - 18, xb - xa, 36, 6, "#EEF1F5"); s.rect(X(p0), ya - 18, X(q) - X(p0), 36, 0, GREEN_L); s.text((X(p0) + X(q)) / 2, ya + 8.5, f"Buy the remaining goods: expected gain {usd(N['ex_gain'])}", 8.2, 700, GREEN_D, "middle")
    for k in range(2 * math.ceil(50 * lo - 1e-9), round(100 * hi) + 1, 2): s.text(X(k / 100), ya + 43, f"{k}%", 7.6, 400, MUTE, "middle"); s.path(f"M{X(k / 100):.1f} {ya + 18} v7", MUTE, 2)
    s.path(f"M{X(p0):.1f} {ya - 32} V{ya + 25}", PURPLE, 4.8); s.lines(X(p0), ya - 68, ["Break-even for the", f"remaining goods: {pct(p0)}"], 7.8, 1.2, w=600, c=PURPLE, a="middle")
    s.path(f"M{X(q):.1f} {ya - 32} V{ya + 25}", INK, 4.8); s.text(X(q) - 8, ya - 42, f"Her chance: {pct(q)}", 7.8, 700, INK, "end")
    s.path(f"M{X(p1):.1f} {ya - 32} V{ya + 25}", RED, 4.8); s.lines(X(p1) + 2, ya - 68, ["One more $1,000 bracelet:", f"break-even {pct(p1, 1)}, so stop"], 7.8, 1.2, w=600, c=RED)
    s.text(650, ya + 74, "Chance of an offer", 7.8, 400, SOFT, "middle")
    return s

def write(s, stem):
    (RES / f"{stem}.svg").write_text(s.out(), encoding="utf-8")
    try:
        from PIL import Image
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = p.chromium.launch(); g = b.new_page(viewport={"width": s.w + 6, "height": s.h + 6}, device_scale_factor=SCALE)
            g.set_content(f'<style>@page{{size:{(s.w + 6) / 200}in {(s.h + 6) / 200}in;margin:0}}html,body{{margin:0;padding:0;background:#fff}}svg{{display:block;width:100%;height:auto}}</style>{s.out()}'); g.evaluate("document.fonts.ready")
            shot = g.screenshot(); g.pdf(path=str(RES / f"{stem}.pdf"), prefer_css_page_size=True, print_background=True); b.close()
        Image.open(io.BytesIO(shot)).convert("RGB").save(RES / f"{stem}.png", optimize=True, dpi=(SCALE * 200, SCALE * 200))
        print(f"{stem}: SVG, PDF, and PNG written")
    except Exception as e:                      # Playwright, its browser, or Pillow is missing: keep the PDF and PNG copies that are already there
        print(f"{stem}: SVG written; PDF and PNG copies left as they are ({type(e).__name__})")

if __name__ == "__main__":
    write(exhibit_1(), "exhibit_1_two_routes")
    write(exhibit_12(), "exhibit_12_four_steps")
