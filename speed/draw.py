"""Draw the profile picture: every square is one token, shown at its measured speed.

    pip install fonttools brotli
    python speed/draw.py BricolageGrotesque.ttf

Font: Bricolage Grotesque, SIL Open Font License 1.1 (github.com/ateliertriay/bricolage).
"""
import base64, io, math, sys
from pathlib import Path
from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

SECONDS, HOLD = 4, 4
LANES = [  # label, tokens a second, colour
    ("You, reading this", 5, "you"),
    ("A 95B model writing text", 119, "it"),
    ("The same model editing a file", 251, "it"),
    ("A 35B model editing files for 8 agents", 1110, "it"),
]
TITLE = {"wide": ["Four seconds on my laptop, in real time"],
         "small": ["Four seconds on my", "laptop, in real time"]}
NOTE = {"wide": ["One square is one token, about three quarters of a word."],
        "small": ["One square is one token,", "about three quarters of a word."]}
BLUE, WHITE, YELLOW, SOFT = "#1F35D6", "#F3F5FF", "#FFD43B", "#C5CEFF"


def font(path, weight, width, text):
    face = instantiateVariableFont(TTFont(path), {"wght": weight, "wdth": width, "opsz": 24 if weight < 700 else 60})
    options = Options()
    options.flavor, options.layout_features = "woff2", ["kern", "tnum", "ccmp"]
    cut = Subsetter(options)
    cut.populate(text=text)
    cut.subset(face)
    face.flavor = "woff2"
    out = io.BytesIO()
    face.save(out)
    return base64.b64encode(out.getvalue()).decode()


def draw(kind, path):
    wide = kind == "wide"
    pad, pitch, columns = (40, 6.4, 125) if wide else (22, 4.7, 80)
    gap, inner = pitch * .2, pitch * columns
    unit = " a second" if wide else "/s"
    width = inner + 2 * pad
    big, small = (43, 19) if wide else (36, 17)
    period, css, body, y = SECONDS + HOLD, [], [], pad + big * .74
    for line in TITLE[kind]:
        body.append(f'<text class="t" x="{pad}" y="{y:.1f}">{line}</text>')
        y += big * 1.04
    y += small * .1
    for lane, (label, rate, colour) in enumerate(LANES):
        y += small * 1.3
        body.append(f'<text class="l" x="{pad}" y="{y:.1f}">{label}</text>'
                    f'<text class="l n" x="{pad + inner - gap:.1f}" y="{y:.1f}">{rate:,}{unit}</text>')
        y += small * .55
        left, cells_art, covers = rate * SECONDS, [], []
        rows = math.ceil(left / columns)
        for row in range(rows):
            cells = min(columns, left - row * columns)
            start = row * columns / rate / period * 100
            end = start + cells / rate / period * 100
            w, top = cells * pitch, row * pitch
            slide = w + gap  # half a gap past the squares on each side, so no edge shows through
            css.append(f"@keyframes a{lane}_{row}{{0%{{transform:none}}{start:.3f}%{{transform:none;"
                       f"animation-timing-function:steps({cells},start)}}{end:.3f}%,100%{{transform:translateX({slide:.1f}px)}}}}"
                       f"#a{lane}_{row}{{animation:a{lane}_{row} {period}s linear infinite}}")
            cells_art.append(f'<path d="M{gap / 2:.2f} {top + pitch / 2:.2f}H{w - gap / 2:.2f}"/>')
            covers.append(f'<rect id="a{lane}_{row}" class="c" x="{-gap / 2:.2f}" y="{top - gap / 2:.2f}" '
                          f'width="{slide:.1f}" height="{pitch + gap:.2f}" style="--w:{slide:.1f}px"/>')
        body.append(f'<svg x="{pad}" y="{y:.1f}" width="{inner:.1f}" height="{rows * pitch:.1f}">'
                    f'<g class="{colour}">{"".join(cells_art)}</g>{"".join(covers)}</svg>')
        y += rows * pitch
        y += small * .35
    y += small * .3
    for line in NOTE[kind]:
        y += small * 1.15
        body.append(f'<text class="s" x="{pad}" y="{y:.1f}">{line}</text>')
    height = y + pad * .8
    letters = "".join(TITLE[kind])
    words = "".join(NOTE[kind]) + "".join(f"{l}{r:,}{unit}" for l, r, _ in LANES) + "0123456789,"
    side = pitch - gap
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:.0f} {height:.0f}" role="img">
<title>Four seconds in real time: you read about 20 tokens, a 35B model on one laptop writes 4,440</title>
<style>
@font-face{{font-family:H;src:url(data:font/woff2;base64,{font(path, 700, 82, letters)})}}
@font-face{{font-family:B;src:url(data:font/woff2;base64,{font(path, 500, 92, words)})}}
.t{{font:{big}px H,sans-serif;letter-spacing:-.012em;fill:{WHITE}}}
.l{{font:{small}px B,sans-serif;fill:{WHITE}}}.n{{text-anchor:end;font-feature-settings:"tnum"}}
.s{{font:{small * .88:.1f}px B,sans-serif;fill:{SOFT}}}
path{{fill:none;stroke-width:{side:.2f};stroke-dasharray:{side:.2f} {gap:.2f}}}
.you{{stroke:{YELLOW}}}.it{{stroke:{WHITE}}}
.c{{fill:{BLUE};transform:translateX(var(--w))}}
{"".join(css)}
@media (prefers-reduced-motion:reduce){{.c{{animation:none!important}}}}
</style>
<rect width="100%" height="100%" rx="6" fill="{BLUE}"/>
{"".join(body)}
</svg>
'''
    out = Path(__file__).with_name(f"{kind}.svg")
    out.write_text(svg, encoding="utf-8", newline="\n")
    print(out.name, len(svg) // 1024, "KB", f"{width:.0f}x{height:.0f}")


if __name__ == "__main__":
    for size in ("wide", "small"):
        draw(size, sys.argv[1])
