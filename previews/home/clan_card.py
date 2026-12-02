"""Render clan-card.html: an OSRS Clans card on Home, in several places.

Run: python clan_card.py  (writes clan-card.html beside this file)
"""

from pathlib import Path

from home_parts import PHOTO, POSTER, TABLET, card, frame, hero, who_we_are

VIEWS = [("phone", 375), ("medium", 768), ("wide", 1200)]
LEFT = "flex flex-col items-start gap-4"
RIGHT = "flex flex-col items-end gap-4"
CENTRE = "flex flex-col items-center gap-4"


def under_photo(column: str, embed: tuple[str, int, int]) -> str:
    return hero(f'<div class="min-w-0 {column}">{PHOTO}{card(embed)}</div>') + who_we_are()


def photo_corner() -> str:
    media = f'<div class="relative min-w-0">{PHOTO}{card(TABLET, "mt-4 lg:mt-0 lg:absolute lg:bottom-4 lg:right-4 shadow-lg")}</div>'
    return hero(media) + who_we_are()


def under_buttons(embed: tuple[str, int, int]) -> str:
    return hero(under_buttons=card(embed, "mt-7")) + who_we_are()


def beside_who_we_are() -> str:
    return hero() + who_we_are(card(POSTER, "mt-6 lg:mt-0 shrink-0"))


def band_under_hero() -> str:
    return hero() + f'<section class="flex justify-center">{card(POSTER)}</section>' + who_we_are()


def today() -> str:
    return hero() + who_we_are()


ROUND_2 = [
    ("R1 Photo corner", "The tablet card over the lower right corner of the photo on wide windows, under the photo on narrow ones.", photo_corner()),
    ("R2 Under the buttons, tablet", "The tablet card in the text column, under the Discord and Wise Old Man buttons.", under_buttons(TABLET)),
    ("R3 Under the buttons, poster", "The poster card in the text column, under the buttons.", under_buttons(POSTER)),
    ("R4 Beside Who we are", "The poster card on the right of the Who we are text on wide windows, under the text on narrow ones.", beside_who_we_are()),
    ("R5 Band under the hero", "The poster card centred in its own band between the hero and Who we are.", band_under_hero()),
    ("Today", "No card.", today()),
]

ROUND_1 = [
    ("P1 Poster left", "The poster card (480 x 270) under the photo, on the left edge.", under_photo(LEFT, POSTER)),
    ("P2 Poster right", "The poster card under the photo, on the right edge.", under_photo(RIGHT, POSTER)),
    ("P3 Poster centre", "The poster card under the photo, in the centre.", under_photo(CENTRE, POSTER)),
    ("T1 Tablet left", "The tablet card (400 x 168) under the photo, on the left edge.", under_photo(LEFT, TABLET)),
    ("T2 Tablet right", "The tablet card under the photo, on the right edge.", under_photo(RIGHT, TABLET)),
    ("T3 Tablet centre", "The tablet card under the photo, in the centre.", under_photo(CENTRE, TABLET)),
]


def row(name: str, note: str, body: str) -> str:
    cells = "".join(
        frame(view, width, body, mode) for view, width in VIEWS for mode in ("", "light")
    )
    return (
        "<tr>"
        f'<th scope="row" class="p-3 align-top text-left"><p class="font-rs-bold text-base">{name}</p>'
        f'<p class="text-sm text-muted-foreground font-normal">{note}</p></th>'
        f'<td class="p-3 align-top"><div class="space-y-4">{cells}</div></td>'
        "</tr>"
    )


def table(candidates: list[tuple[str, str, str]]) -> str:
    rows = "".join(row(*c) for c in candidates)
    return (
        '<table class="bench w-full"><thead><tr class="text-left text-sm text-muted-foreground">'
        '<th class="p-3 w-64">Option</th><th class="p-3">Home</th>'
        f"</tr></thead><tbody>{rows}</tbody></table>"
    )


BENCH_CSS = """
table.bench { border-collapse: collapse; }
table.bench th, table.bench td { border: 1px solid var(--border); vertical-align: top; }
"""


def page() -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Home clan card</title>
<link rel="stylesheet" href="product.css">
<style>{BENCH_CSS}</style>
</head>
<body class="bg-background text-foreground">
<main class="p-6 space-y-4">
<h1 class="font-rs-bold text-2xl text-mark">Home clan card</h1>
<p class="text-sm text-muted-foreground">An OSRS Clans card on Home: the poster card (480 x 270) or the tablet card (400 x 168). Each row shows the hero and Who we are at the phone, medium and wide window widths, in dark and light mode. The cards load live from osrsclans.cc. A card shrinks to its column where the column is narrower than the card.</p>
<h2 class="font-rs-bold text-xl">Round 2: other places on Home</h2>
<p class="text-sm text-muted-foreground">Round 1 put the card under the photo, and no option fit. These put it on the photo, in the text column, beside Who we are, or in a band of its own.</p>
{table(ROUND_2)}
<h2 class="font-rs-bold text-xl">Round 1: under the clan photo</h2>
{table(ROUND_1)}
</main>
</body>
</html>
"""


if __name__ == "__main__":
    out = Path(__file__).with_name("clan-card.html")
    out.write_text(page(), encoding="utf-8")
    print(f"wrote {out}")
