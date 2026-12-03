"""Render item-glow.html: an orange drop shadow on the frenzy card item icons.

Run: python item_glow.py  (writes item-glow.html beside this file)
"""

from pathlib import Path

ART = "art/item-glow"
INFO_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="2" stroke-linecap="round" '
    'stroke-linejoin="round" class="lucide lucide-info h-4 w-4" aria-hidden="true">'
    '<circle cx="12" cy="12" r="10"></circle><path d="M12 16v-4"></path>'
    '<path d="M12 8h.01"></path></svg>'
)

# (item id, name, required + duplicates, obtained, points, state class)
ITEMS = [
    (2425, "Vorkath's head", 1, 1, 26, "text-green-500"),
    (22006, "Skeletal visage", 1, 0, 3214, ""),
    (11286, "Draconic visage", 2, 1, 3214, "text-yellow-500"),
    (22111, "Dragonbone necklace", 1, 0, 1607, ""),
    (22106, "Jar of Decay", 1, 0, 1286, ""),
    (21992, "Vorki", 1, 0, 1286, ""),
]

ROUND_5 = [
    ("S1 Black stroke", "A hard 1px black outline, as on the in-game item sprites, then today's glow.", "var(--s1)"),
    ("S2 Blue stroke", "A hard 1px outline in the theme blue, then today's glow.", "var(--s2)"),
    ("S3 Orange stroke", "A hard 1px outline in the theme orange, then today's glow.", "var(--s3)"),
    ("S4 Text stroke", "A hard 1px outline in the text colour: light in dark mode, dark in light mode, then today's glow.", "var(--s4)"),
    ("Today", "The built G2 Rim split 45 up, dimmed: a soft 1px blue rim and the split glow.", "var(--today)"),
]

ROUND_4 = [
    ("G2 Rim split 45 up, dimmed", "Round 3 up, with the orange glow at 60% and the blue glow at 55%.", "var(--g2-rim-up-dim)"),
    ("G2 Rim split 45 down, dimmed", "Round 3 down, with the orange glow at 60% and the blue glow at 55%.", "var(--g2-rim-down-dim)"),
    ("G2 Rim split 45 up", "Round 3, orange at 75%, blue at 70%.", "var(--g2-rim-up)"),
    ("G2 Rim split 45 down", "Round 3, orange at 75%, blue at 70%.", "var(--g2-rim-down)"),
]

ROUND_3 = [
    ("G2 Rim split 45 up", "The blue rim, orange glow to the upper right at 45 degrees, blue glow to the lower left.", "var(--g2-rim-up)"),
    ("G2 Rim split 45 down", "The blue rim, orange glow to the lower right at 45 degrees, blue glow to the upper left.", "var(--g2-rim-down)"),
    ("G2 Split", "Round 2 G2 Split, close to horizontal.", "var(--g2-split)"),
    ("G2 Blue rim", "Round 2 G2 Blue rim.", "var(--g2-rim)"),
]

ROUND_2 = [
    ("G2 Split", "Orange from the top right, blue from the left, the same sides as the page wash.", "var(--g2-split)"),
    ("G2 Blue rim", "A thin blue rim inside the G2 orange glow.", "var(--g2-rim)"),
    ("G2 Blue halo", "The G2 orange glow inside a wider, faint blue halo.", "var(--g2-halo)"),
    ("G2", "Round 1 G2, orange only.", "var(--g2)"),
    ("Today", "No shadow on the item icons.", "none"),
]

CANDIDATES = [
    ("Today", "No shadow on the item icons.", "none"),
    ("G1 Edge", "A tight orange rim that follows the item outline.", "var(--g1)"),
    ("G2 Glow", "A soft orange glow in the site's primary colour.", "var(--g2)"),
    ("G3 Two-tone", "A dark orange rim inside a light orange glow: the two ends of the heading gradient.", "var(--g3)"),
]

VIEWS = [("phone", 343), ("medium", 352), ("wide", 318)]


def pips(total: int, filled: int) -> str:
    dots = "".join(
        f'<span class="h-2 w-2 rounded-full {"bg-green-500" if i < filled else "bg-muted-foreground/30"}"></span>'
        for i in range(total)
    )
    return f'<span class="flex gap-0.5" title="{min(filled, total)}/{total}">{dots}</span>'


def item_row(item: tuple, glow: str) -> str:
    item_id, name, total, got, points, state = item
    earned = points if got else 0
    pts_class = state if earned else "text-muted-foreground"
    return (
        '<li class="flex items-center gap-2.5 rounded-md bg-muted/40 px-2 py-1.5 text-sm">'
        f'<img src="{ART}/item-{item_id}.webp" alt="{name}" class="h-6 w-6 object-contain shrink-0" style="filter: {glow}">'
        f'<span class="flex-1 min-w-0 truncate {state}">{name}</span>'
        f"{pips(total, got)}"
        f'<span class="w-12 text-right text-xs font-semibold tabular-nums {pts_class}">+{points}</span>'
        "</li>"
    )


def card(glow: str) -> str:
    rows = "".join(item_row(item, glow) for item in ITEMS)
    return (
        '<article class="rounded-xl border bg-card p-4 space-y-3">'
        '<div class="grid grid-cols-[2.25rem_minmax(0,1fr)] gap-3">'
        f'<img src="{ART}/npc-8059.webp" alt="Vorkath" class="h-9 w-9 object-contain">'
        '<div class="flex min-w-0 flex-col justify-between gap-1"><div>'
        '<h3 class="font-rs-bold text-lg leading-tight text-yellow-500">Vorkath</h3>'
        '<p class="flex flex-wrap gap-x-3 text-sm text-muted-foreground">'
        "<span>2/6</span><span>3,240 pts</span></p></div>"
        '<div class="flex justify-end"><button type="button" aria-label="Rates for Vorkath" '
        'class="inline-grid h-7 w-7 place-items-center rounded-full border text-muted-foreground '
        f'hover:text-primary">{INFO_SVG}</button></div></div></div>'
        '<div class="h-1.5 overflow-hidden rounded-full bg-muted">'
        '<div class="h-full rounded-full bg-primary" style="width: 33.3%"></div></div>'
        f'<div class="relative"><ul class="space-y-1">{rows}</ul></div>'
        "</article>"
    )


def variants(glow: str, mode: str) -> str:
    cells = "".join(
        f'<div data-bench-size="{view}" class="space-y-1">'
        f'<p class="text-xs text-muted-foreground">{view}, {width}px</p>'
        f'<div style="width: {width}px">{card(glow)}</div></div>'
        for view, width in VIEWS
    )
    return f'<div class="{mode} bg-background text-foreground p-4 flex flex-wrap gap-4">{cells}</div>'


def row(name: str, note: str, glow: str) -> str:
    return (
        "<tr>"
        f'<th scope="row" class="p-3 align-top text-left"><p class="font-rs-bold text-base">{name}</p>'
        f'<p class="text-sm text-muted-foreground font-normal">{note}</p>'
        f'<code class="text-xs text-muted-foreground font-normal">{glow}</code></th>'
        f'<td class="p-0 align-top">{variants(glow, "")}</td>'
        f'<td class="p-0 align-top">{variants(glow, "light")}</td>'
        "</tr>"
    )


TOKENS = """
:root, .light {
  --g1: drop-shadow(0 0 1px var(--mk-orange)) drop-shadow(0 0 1px var(--mk-orange));
  --g2-orange: color-mix(in srgb, var(--primary) 75%, transparent);
  --g2: drop-shadow(0 0 4px var(--g2-orange));
  --g2-split: drop-shadow(2px -1px 3px var(--g2-orange))
    drop-shadow(-2px 1px 3px color-mix(in srgb, var(--mk-blue) 70%, transparent));
  --g2-rim: drop-shadow(0 0 1px var(--mk-blue)) drop-shadow(0 0 4px var(--g2-orange));
  --g2-halo: drop-shadow(0 0 3px var(--g2-orange))
    drop-shadow(0 0 7px color-mix(in srgb, var(--mk-blue) 55%, transparent));
  --g2-blue: color-mix(in srgb, var(--mk-blue) 70%, transparent);
  --g2-rim-up: drop-shadow(0 0 1px var(--mk-blue))
    drop-shadow(1.5px -1.5px 3px var(--g2-orange)) drop-shadow(-1.5px 1.5px 3px var(--g2-blue));
  --g2-rim-down: drop-shadow(0 0 1px var(--mk-blue))
    drop-shadow(1.5px 1.5px 3px var(--g2-orange)) drop-shadow(-1.5px -1.5px 3px var(--g2-blue));
  --g2-orange-dim: color-mix(in srgb, var(--primary) 60%, transparent);
  --g2-blue-dim: color-mix(in srgb, var(--mk-blue) 55%, transparent);
  --g2-rim-up-dim: drop-shadow(0 0 1px var(--mk-blue))
    drop-shadow(1.5px -1.5px 3px var(--g2-orange-dim)) drop-shadow(-1.5px 1.5px 3px var(--g2-blue-dim));
  --g2-rim-down-dim: drop-shadow(0 0 1px var(--mk-blue))
    drop-shadow(1.5px 1.5px 3px var(--g2-orange-dim)) drop-shadow(-1.5px -1.5px 3px var(--g2-blue-dim));
  --today: drop-shadow(0 0 1px var(--mk-blue))
    drop-shadow(1.5px -1.5px 3px color-mix(in srgb, var(--primary) 60%, transparent))
    drop-shadow(-1.5px 1.5px 3px color-mix(in srgb, var(--mk-blue) 55%, transparent));
  --s1: drop-shadow(1px 0 0 #000) drop-shadow(-1px 0 0 #000)
    drop-shadow(0 1px 0 #000) drop-shadow(0 -1px 0 #000) var(--today);
  --s2: drop-shadow(1px 0 0 var(--mk-blue)) drop-shadow(-1px 0 0 var(--mk-blue))
    drop-shadow(0 1px 0 var(--mk-blue)) drop-shadow(0 -1px 0 var(--mk-blue)) var(--today);
  --s3: drop-shadow(1px 0 0 var(--mk-orange)) drop-shadow(-1px 0 0 var(--mk-orange))
    drop-shadow(0 1px 0 var(--mk-orange)) drop-shadow(0 -1px 0 var(--mk-orange)) var(--today);
  --s4: drop-shadow(1px 0 0 var(--foreground)) drop-shadow(-1px 0 0 var(--foreground))
    drop-shadow(0 1px 0 var(--foreground)) drop-shadow(0 -1px 0 var(--foreground)) var(--today);
}
:root {
  --g3: drop-shadow(0 0 1px #ff6a00) drop-shadow(0 0 5px rgb(255 179 71 / 0.6));
}
.light {
  --g3: drop-shadow(0 0 1px #d24f00) drop-shadow(0 0 5px rgb(233 132 0 / 0.55));
}
table.bench { border-collapse: collapse; }
table.bench th, table.bench td { border: 1px solid var(--border); vertical-align: top; }
"""


def table(candidates: list[tuple[str, str, str]]) -> str:
    rows = "".join(row(*c) for c in candidates)
    return (
        '<table class="bench w-full"><thead><tr class="text-left text-sm text-muted-foreground">'
        '<th class="p-3 w-64">Option</th><th class="p-3">Dark</th><th class="p-3">Light</th>'
        f"</tr></thead><tbody>{rows}</tbody></table>"
    )


def page() -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Frenzy item glow</title>
<link rel="stylesheet" href="product-item-glow.css">
<style>{TOKENS}</style>
</head>
<body class="bg-background text-foreground">
<main class="p-6 space-y-4">
<h1 class="font-rs-bold text-2xl text-mark">Frenzy item glow</h1>
<p class="text-sm text-muted-foreground">A drop shadow on the item icons of a frenzy card. Each row shows the card at the phone, medium and wide board widths, in dark and light mode. The card is mock data on real Vorkath art.</p>
<h2 class="font-rs-bold text-xl">Round 5: an outline stroke inside the glow</h2>
<p class="text-sm text-muted-foreground">A hard 1px outline around the item icon, drawn before today's glow, so the icon edge stays sharp against the shadow. Each stroke keeps today's glow outside it.</p>
{table(ROUND_5)}
<h2 class="font-rs-bold text-xl">Round 4: the round 3 glow, dimmed</h2>
<p class="text-sm text-muted-foreground">Both round 3 diagonals with a dimmer split glow. The blue rim keeps its strength.</p>
{table(ROUND_4)}
<h2 class="font-rs-bold text-xl">Round 3: blue rim and split at 45 degrees</h2>
<p class="text-sm text-muted-foreground">The G2 Blue rim joined with G2 Split, the split turned to a 45 degree diagonal. "45 right" reads two ways, so both diagonals show: orange up to the right, and orange down to the right.</p>
{table(ROUND_3)}
<h2 class="font-rs-bold text-xl">Round 2: G2 with the site's blue</h2>
<p class="text-sm text-muted-foreground">G2 was picked. These add the theme blue (<code>--mk-blue</code>), the second colour of the page wash, to the G2 orange glow.</p>
{table(ROUND_2)}
<h2 class="font-rs-bold text-xl">Round 1: an orange shadow</h2>
<p class="text-sm text-muted-foreground">G1 and G2 use the theme's orange and primary tokens, G3 the two ends of the heading gradient.</p>
{table(CANDIDATES)}
</main>
</body>
</html>
"""


if __name__ == "__main__":
    out = Path(__file__).with_name("item-glow.html")
    out.write_text(page(), encoding="utf-8")
    print(f"wrote {out}")
