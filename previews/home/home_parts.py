"""The Home page markup the clan card bench draws: the hero, Who we are, the card."""

from html import escape

DISCORD_PATH = (
    "M13.545 2.907a13.2 13.2 0 0 0-3.257-1.011.05.05 0 0 0-.052.025c-.141.25-.297.577-.406.833a12.2 12.2 0 0 0-3.658 0 8 8 0 0 0-.412-.833.05.05 0 0 0-.052-.025c-1.125.194-2.22.534-3.257 1.011a.04.04 0 0 0-.021.018C.356 6.024-.213 9.047.066 12.032q.003.022.021.037a13.3 13.3 0 0 0 3.995 2.02.05.05 0 0 0 .056-.019q.463-.63.818-1.329a.05.05 0 0 0-.01-.059l-.018-.011a9 9 0 0 1-1.248-.595.05.05 0 0 1-.02-.066l.015-.019q.127-.095.248-.195a.05.05 0 0 1 .051-.007c2.619 1.196 5.454 1.196 8.041 0a.05.05 0 0 1 .053.007q.121.1.248.195a.05.05 0 0 1-.004.085 8 8 0 0 1-1.249.594.05.05 0 0 0-.03.03.05.05 0 0 0 .003.041c.24.465.515.909.817 1.329a.05.05 0 0 0 .056.019 13.2 13.2 0 0 0 4.001-2.02.05.05 0 0 0 .021-.037c.334-3.451-.559-6.449-2.366-9.106a.03.03 0 0 0-.02-.019m-8.198 7.307c-.789 0-1.438-.724-1.438-1.612s.637-1.613 1.438-1.613c.807 0 1.45.73 1.438 1.613 0 .888-.637 1.612-1.438 1.612m5.316 0c-.788 0-1.438-.724-1.438-1.612s.637-1.613 1.438-1.613c.807 0 1.451.73 1.438 1.613 0 .888-.631 1.612-1.438 1.612"
)
DISCORD_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="-3 -3 22 22" class="h-4 w-4">'
    f'<path fill="#5865F2" fill-rule="evenodd" d="{DISCORD_PATH}"></path></svg>'
)
BUTTON = (
    "inline-flex items-center justify-center gap-2 whitespace-nowrap rounded-lg text-sm "
    "font-medium transition-all shrink-0 outline-none h-10 px-6 has-[>svg]:px-4"
)
PRIMARY = f"{BUTTON} bg-mark text-primary-foreground font-semibold hover:brightness-110"
OUTLINE = (
    f"{BUTTON} border bg-background shadow-xs hover:bg-accent hover:text-accent-foreground "
    "dark:bg-input/30 dark:border-input dark:hover:bg-input/50"
)
PHOTO = (
    '<img src="art/clan-photo.png" alt="Iron Foundry clan photograph" '
    'class="aspect-video w-full rounded-xl border border-border object-cover">'
)
WHO_WE_ARE = [
    "Iron Foundry is a community of like-minded Ironmen/Ironwomen in Old School Runescape. We pride ourselves on the varying skill levels and progression levels of our players. Our focus is always creating a fun environment for everyone to relax and enjoy their time in-game.",
    "We have a progression system based on your achievements ingame, a mentorship program to help take any next steps for your account, a dedicated event team, and even just a nice place to bank stand and chat if thats more your style!",
    "No requirements to join! We have a spot for you even if you are just coming off Tutorial Island or rocking Blorva. If you are looking for community to grow with, learn new skills, and make friends join our ranks!",
]
TABLET = ("tablet", 400, 168)
POSTER = ("poster", 480, 270)

# Tailwind generates these utilities on the product build; the copied stylesheet lacks them.
UTILITIES = """
@media (width >= 64rem) {
  .lg\\:bottom-4 { bottom: calc(var(--spacing) * 4); }
  .lg\\:right-4 { right: calc(var(--spacing) * 4); }
  .lg\\:mt-0 { margin-top: 0; }
  .lg\\:flex { display: flex; }
  .lg\\:items-start { align-items: flex-start; }
  .lg\\:gap-8 { gap: calc(var(--spacing) * 8); }
}
"""


def card(embed: tuple[str, int, int], extra: str = "") -> str:
    look, width, height = embed
    return (
        f'<iframe src="https://osrsclans.cc/embed/clans/ironfoundry/{look}" width="{width}" '
        f'height="{height}" title="Iron Foundry on OSRS Clans" loading="lazy" '
        f'class="block max-w-full border-0 {extra}"></iframe>'
    )


def hero(media: str = PHOTO, under_buttons: str = "") -> str:
    return (
        '<section class="grid grid-cols-1 items-center gap-8 md:grid-cols-2 md:gap-12">'
        '<div class="min-w-0">'
        '<img src="art/logo.png" alt="Iron Foundry monogram" class="mb-4 h-16 w-16 md:h-20 md:w-20">'
        '<h1 class="font-rs-bold text-5xl leading-none text-mark md:text-7xl">Iron Foundry</h1>'
        '<p class="mt-3 text-xl text-mk-body">An Ironman focused Mixed PvM Clan</p>'
        '<div class="mt-7 flex flex-wrap gap-3">'
        f'<a class="{PRIMARY}" href="https://discord.gg/ironfoundry">{DISCORD_SVG}Join us on Discord</a>'
        f'<a class="{OUTLINE}" href="https://wiseoldman.net/groups/9403">'
        '<img src="https://avatars.githubusercontent.com/u/65183441?v=4" alt="Wise Old Man logo" '
        'class="h-5 w-5 rounded-sm">Wise Old Man</a>'
        f"</div>{under_buttons}</div>{media}</section>"
    )


def who_we_are(aside: str = "") -> str:
    text = "".join(f"<p>{p}</p>" for p in WHO_WE_ARE)
    body = f'<div class="space-y-3 leading-relaxed text-mk-body">{text}</div>'
    if aside:
        body = f'<div class="lg:flex lg:items-start lg:gap-8"><div class="min-w-0 flex-1">{body}</div>{aside}</div>'
    return (
        '<section class="rounded-xl border border-border bg-card p-6">'
        f'<h2 class="mb-3 font-rs-bold text-3xl text-foreground">Who we are</h2>{body}</section>'
    )


def window(body: str, mode: str) -> str:
    return (
        f'<!doctype html><html class="{mode}"><head><meta charset="utf-8">'
        f'<link rel="stylesheet" href="product.css"><style>{UTILITIES}</style></head>'
        '<body class="bg-background text-foreground"><div class="px-6 pt-6 pb-6">'
        f'<div class="mx-auto w-full max-w-6xl space-y-14">{body}</div></div></body></html>'
    )


def frame(view: str, width: int, body: str, mode: str) -> str:
    title = f"{view}, {width}px window, {mode or 'dark'}"
    fit = "this.style.height=this.contentDocument.documentElement.scrollHeight+'px'"
    return (
        f'<div data-bench-size="{view}" class="space-y-1">'
        f'<p class="text-xs text-muted-foreground">{title}</p>'
        f'<iframe title="{title}" width="{width}" height="600" class="block border-0" '
        f'onload="{fit}" srcdoc="{escape(window(body, mode), quote=True)}"></iframe></div>'
    )
