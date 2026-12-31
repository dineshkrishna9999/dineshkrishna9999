"""Draw the sky as one self-contained SVG for each layout and theme."""

import base64
import math
import random
import textwrap
from dataclasses import dataclass
from datetime import UTC, datetime
from html import escape
from pathlib import Path

from models import MESSAGE_TEXT, Cloud, Edition

FONTS_DIR = Path(__file__).parent / "fonts"
MAX_SUBTITLE_CHARS = 22
MONSOON_MONTHS = range(6, 10)
KNOWN_NEW_MOON = datetime(2000, 1, 6, 18, 14, tzinfo=UTC)
LUNAR_MONTH_DAYS = 29.530588853


@dataclass(frozen=True)
class CloudFace:
    """What a drifting cloud shows. A dashed cloud is an invitation."""

    title: str
    subtitle: str
    dashed: bool = False


INVITATION = CloudFace("Your cloud here", "send one below", dashed=True)
PROJECT_FACES = [
    CloudFace("A TV in Telugu", "Cheppandi"),
    CloudFace("PDFs, no vectors", "PageIndex Lab"),
    CloudFace("Family AI memory", "Gurthu"),
    CloudFace("Your stack, briefed", "FirstToKnow"),
    CloudFace("Catch a worse agent", "ADK Agent Evaluation"),
    CloudFace("A TV with no ads", "OG TV Launcher"),
    CloudFace("Start Python faster", "Python Template"),
]
# The big cloud already belongs to Meghasandesam, so it is not in the list above.
PROJECT_LAMPS = len(PROJECT_FACES) + 1


@dataclass(frozen=True)
class Theme:
    name: str
    is_night: bool
    sky: tuple[str, str, str]
    ink: str
    text: str
    cloud: str
    far_hill: str
    near_hill: str
    field: str
    field_line: str
    silhouette: str
    rim: str
    wall: str
    room: str
    roof: str
    roof_line: str


DAY = Theme(
    name="day", is_night=False, sky=("#a9d2fb", "#dcecfb", "#fff0d2"),
    ink="#2453b8", text="#12204a", cloud="#fffdf8", far_hill="#a9c4d8", near_hill="#6fa287",
    field="#8fbf5f", field_line="#5f9345", silhouette="#1b2b3f", rim="none",
    wall="#fbe9c9", room="#5b6f96", roof="#c8613b", roof_line="#8f3c22",
)
NIGHT = Theme(
    name="night", is_night=True, sky=("#070d26", "#1b2456", "#7a5283"),
    ink="#a9c3ff", text="#f3f6ff", cloud="#1d2958", far_hill="#454a86", near_hill="#2c3b72",
    field="#17294a", field_line="#33527a", silhouette="#050918", rim="#8ba3e6",
    wall="#6a5a7c", room="#4a62a6", roof="#8a4350", roof_line="#4a2432",
)


@dataclass(frozen=True)
class Placement:
    x: int
    y: int
    scale: float


@dataclass(frozen=True)
class Layout:
    name: str
    width: int
    height: int
    title: Placement
    tagline: Placement
    sun: Placement
    news: Placement
    cloud_scale: float
    # The best-placed slots come first. Slots outside the frame are hidden when motion is off.
    slots: tuple[tuple[int, int], ...]
    drift_start: int
    drift_length: int
    drift_seconds: int
    visitors_shown: int
    max_lamps: int
    far_hill: str
    near_hill: str
    field: str
    field_top: int
    developer: Placement
    house: Placement
    palms: tuple[Placement, ...]


DESKTOP = Layout(
    name="desktop", width=1200, height=800,
    title=Placement(52, 96, 60), tagline=Placement(55, 134, 21),
    sun=Placement(420, 252, 0.8), news=Placement(884, 218, 1), cloud_scale=1,
    slots=((510, 388), (320, 468), (130, 388), (700, 468), (890, 388), (1080, 468), (-60, 468), (1270, 388)),
    drift_start=-160, drift_length=1520, drift_seconds=110, visitors_shown=5, max_lamps=100,
    far_hill="M0 590Q150 500 330 566T640 556T930 540T1200 572V800H0z",
    near_hill="M0 660Q110 590 232 598T520 676Q780 640 1200 668V800H0z",
    field="M0 706Q300 676 620 700T1200 696V800H0z", field_top=694,
    developer=Placement(232, 600, 1.25), house=Placement(930, 704, 1),
    palms=(Placement(1090, 706, 1), Placement(1144, 714, 0.78), Placement(60, 668, 0.8)),
)
PHONE = Layout(
    name="phone", width=540, height=850,
    title=Placement(30, 66, 51), tagline=Placement(32, 104, 24),
    sun=Placement(462, 206, 0.62), news=Placement(270, 338, 1), cloud_scale=1.1,
    slots=((132, 520), (408, 520), (684, 520), (960, 520), (-144, 520)),
    drift_start=-145, drift_length=1380, drift_seconds=100, visitors_shown=2, max_lamps=40,
    far_hill="M0 640Q90 590 190 622T400 610T540 626V850H0z",
    near_hill="M0 700Q50 668 104 672T270 736Q400 720 540 736V850H0z",
    field="M0 764Q140 744 290 760T540 756V850H0z", field_top=754,
    developer=Placement(92, 676, 1.1), house=Placement(380, 772, 0.95),
    palms=(Placement(508, 768, 0.85), Placement(24, 724, 0.62)),
)


def place(at: Placement) -> str:
    return f'transform="translate({at.x} {at.y}) scale({at.scale})"'


def fitted_size(text: str, size: float, max_width: float) -> float:
    """Estimate the text width, because SVG cannot shrink text by itself."""

    def weight(char: str) -> float:
        if char in "MW@mw":
            return 0.92
        if char in "iIjltf.,:;'’|! ":
            return 0.31
        return 0.7 if char.isupper() else 0.55

    width = size * sum(weight(char) for char in text)
    return round(min(size, size * max_width / width), 1) if width else size


def font_face(name: str, file_name: str) -> str:
    data = base64.b64encode((FONTS_DIR / file_name).read_bytes()).decode()
    return f"@font-face{{font-family:'{name}';src:url(data:font/woff2;base64,{data}) format('woff2')}}"


def cloud_shape(theme: Theme, base: tuple[int, int, int, int], puffs: list[tuple[int, int, int]], dashed: bool = False) -> str:
    """Draw stroked shapes, then the same shapes without a stroke, so only the outer outline stays."""
    x, y, width, height = base
    shapes = f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{height // 2}"/>'
    shapes += "".join(f'<circle cx="{cx}" cy="{cy}" r="{r}"/>' for cx, cy, r in puffs)
    dash = ' stroke-dasharray="7 7"' if dashed else ""
    bottom = y + height
    hatch = "".join(
        f'<path d="M{x + inset} {bottom - gap}h{length}"/>'
        for inset, gap, length in (
            (height // 2, 7, int(width * 0.42)),
            (int(width * 0.55), 7, int(width * 0.22)),
            (int(width * 0.3), 13, int(width * 0.34)),
        )
    )
    return (
        f'<g fill="{theme.cloud}" stroke="{theme.ink}" stroke-width="5"{dash}>{shapes}</g>'
        f'<g fill="{theme.cloud}">{shapes}</g>'
        f'<g stroke="{theme.ink}" stroke-width="1.6" stroke-linecap="round" opacity=".5">{hatch}</g>'
    )


def drifting_cloud(theme: Theme, layout: Layout, slot: tuple[int, int], face: CloudFace) -> str:
    x, y = slot
    delay = -(x - layout.drift_start) / layout.drift_length * layout.drift_seconds
    outside = "" if 0 < x < layout.width else " outside"
    shape = cloud_shape(theme, (-112, -24, 224, 64), [(-54, -26, 34), (4, -42, 44), (60, -24, 30)], face.dashed)
    subtitle = face.subtitle if len(face.subtitle) <= MAX_SUBTITLE_CHARS else face.subtitle[: MAX_SUBTITLE_CHARS - 1] + "…"
    title_size, subtitle_size = fitted_size(face.title, 19, 166), fitted_size(subtitle, 16.5, 178)
    return (
        f'<g transform="translate(0 {y})"><g class="drift{outside}" transform="translate({x} 0)" style="animation-delay:{delay:.1f}s">'
        f'<g class="sans" text-anchor="middle" transform="scale({layout.cloud_scale})">{shape}'
        f'<text y="-10" font-size="{title_size}" font-weight="700" fill="{theme.text}">{escape(face.title)}</text>'
        f'<text y="14" font-size="{subtitle_size}" fill="{theme.ink}">{escape(subtitle)}</text></g></g></g>'
    )


def sky_faces(layout: Layout, clouds: list[Cloud]) -> list[CloudFace]:
    """The two newest visitors and one invitation lead. Projects fill the slots visitors have not taken."""
    visitors = [CloudFace(MESSAGE_TEXT[c.message], f"@{c.login}") for c in clouds[: layout.visitors_shown]]
    return [*visitors[:2], INVITATION, *visitors[2:], *PROJECT_FACES][: len(layout.slots)]


def headline_lines(headline: str) -> tuple[list[str], float]:
    lines = textwrap.wrap(headline, width=29)
    if len(lines) <= 3:
        # The narrowest wrap with the same number of lines avoids a lonely last word.
        balanced = (textwrap.wrap(headline, width=width) for width in range(12, 30))
        return next(option for option in balanced if len(option) == len(lines)), 27
    return textwrap.wrap(headline, width=36, max_lines=3, placeholder="…"), 22


def news_cloud(theme: Theme, layout: Layout, edition: Edition) -> str:
    lines, size = headline_lines(edition.headline)
    size = min(fitted_size(line, size, 410) for line in lines)
    first_y = -13 - 15.5 * (len(lines) - 1)
    headline = "".join(
        f'<text y="{first_y + 31 * i}" font-size="{size}">{escape(line)}</text>'
        for i, line in enumerate(lines)
    )
    shape = cloud_shape(theme, (-240, -52, 480, 124), [(-150, -48, 66), (-44, -96, 90), (76, -84, 82), (166, -36, 54)])
    return (
        f'<g {place(layout.news)}><g class="bob">{shape}<g text-anchor="middle" fill="{theme.ink}">'
        f'<text class="telugu" y="-108" font-size="26">మేఘసందేశం</text>'
        f'<text class="sans" y="-79" font-size="14" font-weight="700" letter-spacing="1.2">FROM MY DAILY PAPER</text>'
        f'<g class="display" fill="{theme.text}">{headline}</g>'
        f'<text class="sans" y="47" font-size="15">{escape(edition.date)}</text></g></g></g>'
    )


def moon(now: datetime) -> str:
    """Draw the moon in its real phase."""
    phase = ((now - KNOWN_NEW_MOON).total_seconds() / 86400 / LUNAR_MONTH_DAYS) % 1
    is_waning = phase > 0.5
    growth = 1 - phase if is_waning else phase
    shadow_edge = abs(math.cos(2 * math.pi * growth)) * 60
    sweep = 1 if growth > 0.25 else 0
    mirror = -1 if is_waning else 1
    return (
        '<circle r="98" fill="#fff3c9" opacity=".08"/><circle r="60" fill="#2a3365" stroke="#8ba3e6" stroke-width="1.5"/>'
        f'<path transform="scale({mirror} 1)" d="M0-60A60 60 0 0 1 0 60A{shadow_edge:.1f} 60 0 0 {sweep} 0-60z" fill="#fff0c2"/>'
    )


def sun_or_moon(theme: Theme, layout: Layout, now: datetime) -> str:
    if not theme.is_night:
        rays = "".join(f'<path d="M0-78v-22" transform="rotate({angle})"/>' for angle in range(0, 360, 20))
        return (
            f'<g {place(layout.sun)}><circle r="62" fill="#ffc95c"/>'
            f'<g class="spin" stroke="#f2a93b" stroke-width="4" stroke-linecap="round">{rays}</g></g>'
        )
    # A fixed seed keeps the stars in place between renders.
    scatter = random.Random(1)
    text_right, text_bottom = layout.title.x + 590, layout.tagline.y + 45
    stars = []
    for i in range(130):
        x, y = scatter.randrange(layout.width), scatter.randrange(layout.field_top - 200)
        if x > text_right or y > text_bottom:
            stars.append(f'<circle class="twinkle" style="animation-delay:-{i % 7}s" cx="{x}" cy="{y}" r="{1 + (i % 3) * 0.6:.1f}"/>')
    return f'<g fill="#ffffff">{"".join(stars)}</g><g {place(layout.sun)}>{moon(now)}</g>'


def rain(theme: Theme, layout: Layout) -> str:
    """The cloud in Meghaduta sets out with the monsoon, so rain falls from June to September."""
    drops = "".join(
        f'<path class="rain" style="animation-delay:-{(i * 37) % 20 / 10}s" d="M{(i * 211) % (layout.width + 280)} {-40 - (i * 71) % 200}l-7 26"/>'
        for i in range(layout.width // 14)
    )
    return f'<g stroke="{theme.ink}" stroke-width="2" stroke-linecap="round" opacity=".45">{drops}</g>'


def palm(theme: Theme, at: Placement) -> str:
    fronds = "".join(
        f'<path d="M0 0q{dx // 2} {dy - 26} {dx} {dy}q{-dx // 2} {-12 - dy // 3} {-dx} {-dy}z"/>'
        for dx, dy in ((66, 14), (54, 42), (-66, 14), (-54, 42), (34, -26), (-34, -26))
    )
    return (
        f'<g {place(at)} fill="{theme.silhouette}" stroke="{theme.rim}" stroke-width="1.2">'
        f'<path d="M-6 0q10-80-4-158h9q14 78 9 158z"/><g transform="translate(-4 -158)"><g class="sway">{fronds}</g></g></g>'
    )


def rising_puffs(theme: Theme, layout: Layout) -> str:
    puffs = "".join(
        f'<g class="rise" style="animation-delay:-{i * 2}s"><circle cx="50" cy="-44" r="9"/><circle cx="61" cy="-48" r="11"/><circle cx="73" cy="-43" r="8"/></g>'
        for i in range(3)
    )
    return f'<g {place(layout.developer)} fill="{theme.cloud}" stroke="{theme.ink}" stroke-width="1.5">{puffs}</g>'


def developer(theme: Theme, layout: Layout) -> str:
    """The poem's messenger, now with a laptop."""
    return (
        f'<g {place(layout.developer)}><g fill="{theme.silhouette}" stroke="{theme.rim}" stroke-width="1.4">'
        '<path d="M-15 0q-7-44 15-45q17 2 17 25l17 7-3 7-24-6-1 12z"/><circle cx="0" cy="-58" r="12"/>'
        '<path d="M-22 3q2-15 24-13l32 4q9 4 3 10l-54 2z"/></g>'
        '<path d="M34-8l12-24" stroke="#8fd6ff" stroke-width="4" stroke-linecap="round"/>'
        f'<path d="M14-7h21" stroke="{theme.ink}" stroke-width="4" stroke-linecap="round"/></g>'
    )


def house(theme: Theme, layout: Layout) -> str:
    tiles = "".join(f'<path d="M{-128 + 22 * i} 0l{34 - 6 * i} -62"/>' for i in range(1, 12))
    family = "".join(f'<g transform="translate({x} -9)"><circle cy="-19" r="9"/><path d="M-16 0q2-14 16-14t16 14z"/></g>' for x in (-56, -4))
    return (
        f'<g {place(layout.house)}><path d="M70-150v-54M52-200h36M57-190h26" stroke="{theme.silhouette}" stroke-width="3"/>'
        f'<rect x="-108" y="-94" width="216" height="94" fill="{theme.wall}"/>'
        f'<path d="M-134-92l44-66h180l44 66z" fill="{theme.roof}"/>'
        f'<g transform="translate(0 -94)" stroke="{theme.roof_line}" stroke-width="2" opacity=".65">{tiles}</g>'
        f'<rect x="-92" y="-80" width="124" height="80" fill="{theme.room}"/>'
        '<rect class="screen" x="-78" y="-72" width="96" height="50" rx="3" fill="#67c7ff"/><path d="M-37-60l20 11-20 11z" fill="#ffffff"/>'
        f'<g fill="{theme.silhouette}">{family}</g><rect x="54" y="-68" width="36" height="68" fill="{theme.roof_line}"/>'
        f'<g transform="translate(-172 -160)"><path d="M56 20l44 40-12-42z" fill="{theme.cloud}" stroke="{theme.ink}" stroke-width="2.5"/>'
        f'<rect x="-92" y="-25" width="190" height="50" rx="25" fill="{theme.cloud}" stroke="{theme.ink}" stroke-width="2.5"/>'
        f'<path d="M58 17l30 7-4-13z" fill="{theme.cloud}"/>'
        f'<text class="telugu" x="3" y="9" font-size="25" text-anchor="middle" fill="{theme.text}">OG మూవీ పెట్టు</text></g></g>'
    )


def village(theme: Theme, layout: Layout) -> str:
    rows = []
    for i in range(16):
        spread = i / 15
        far_x, near_x = layout.width * (0.15 + 0.7 * spread), layout.width * (-0.6 + 2.2 * spread)
        rows.append(f'<path d="M{near_x:.0f} {layout.height}Q{(far_x * 2 + near_x) / 3:.0f} {layout.field_top + 34} {far_x:.0f} {layout.field_top + 4}"/>')
    palms = "".join(palm(theme, at) for at in layout.palms)
    return (
        f'<path d="{layout.far_hill}" fill="{theme.far_hill}"/><path d="{layout.near_hill}" fill="{theme.near_hill}"/>'
        f'{palms}{house(theme, layout)}{developer(theme, layout)}<path d="{layout.field}" fill="{theme.field}"/>'
        f'<g fill="none" stroke="{theme.field_line}" stroke-width="2.5" opacity=".7">{"".join(rows)}</g>'
    )


def lamps(theme: Theme, layout: Layout, visitor_count: int) -> str:
    """Each project and each visitor has a lit lamp in the field at night and a marigold by day."""
    top, bottom = layout.field_top + 32, layout.height - 14
    spots = []
    for i in range(1, min(PROJECT_LAMPS + visitor_count, layout.max_lamps) + 1):
        # The R2 sequence spreads points evenly, and earlier points never move. The nudge hides its diagonal rows.
        nudge = random.Random(i)
        x = 34 + (0.5 + i * 0.7548776662) % 1 * (layout.width - 68) + nudge.uniform(-14, 14)
        y = top + (0.5 + i * 0.5698402910) % 1 * (bottom - top) + nudge.uniform(-5, 5)
        spots.append((y, x, i))
    drawn = []
    for y, x, i in sorted(spots):
        scale = 0.9 + 0.7 * (y - top) / (bottom - top)
        if theme.is_night:
            art = (
                f'<circle class="glow" style="animation-delay:-{i % 5}s" cy="-9" r="21" fill="url(#glow)"/>'
                '<path d="M0-21q7 8 0 14q-7-6 0-14z" fill="#ffd36b"/><path d="M-11-7h22q-2 9-11 9t-11-9z" fill="#c8693f"/>'
            )
        else:
            art = (
                '<path d="M0 0v-14" stroke="#3f7a35" stroke-width="2.5"/><circle cy="-18" r="7.5" fill="#f58a1f"/>'
                '<circle cy="-18" r="7.5" fill="none" stroke="#ffc23d" stroke-width="3" stroke-dasharray="3 2.2"/><circle cy="-18" r="2.6" fill="#b9501a"/>'
            )
        drawn.append(f'<g transform="translate({x:.0f} {y:.0f}) scale({scale:.2f})">{art}</g>')
    return "".join(drawn)


def stylesheet(layout: Layout) -> str:
    drift_end = layout.drift_start + layout.drift_length
    return f"""
{font_face("Sky Display", "display.woff2")}{font_face("Sky Telugu", "telugu.woff2")}
.display{{font-family:'Sky Display',Georgia,serif}}.telugu{{font-family:'Sky Telugu',sans-serif}}
.sans{{font-family:-apple-system,'Segoe UI',Helvetica,Arial,sans-serif}}
.drift{{animation:drift {layout.drift_seconds}s linear infinite}}.bob{{animation:bob 9s ease-in-out infinite alternate}}
.spin{{animation:spin 90s linear infinite}}.twinkle{{animation:twinkle 5s ease-in-out infinite alternate}}
.sway{{animation:sway 5s ease-in-out infinite alternate}}.rise{{animation:rise 6s ease-out infinite}}
.screen{{animation:screen 7s steps(1) infinite}}.glow{{animation:twinkle 3s ease-in-out infinite alternate}}
.rain{{animation:rain 2s linear infinite}}
@keyframes drift{{from{{transform:translateX({layout.drift_start}px)}}to{{transform:translateX({drift_end}px)}}}}
@keyframes bob{{to{{transform:translateY(8px)}}}}@keyframes spin{{to{{transform:rotate(360deg)}}}}
@keyframes twinkle{{from{{opacity:.4}}to{{opacity:1}}}}@keyframes sway{{from{{transform:rotate(-3deg)}}to{{transform:rotate(3deg)}}}}
@keyframes rise{{from{{transform:translate(0,0);opacity:0}}20%{{opacity:1}}to{{transform:translate(40px,-110px);opacity:0}}}}
@keyframes screen{{0%{{fill:#67c7ff}}30%{{fill:#ffb35c}}55%{{fill:#8be0a4}}80%{{fill:#c79bff}}}}
@keyframes rain{{to{{transform:translate(-280px,1040px)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.rise,.outside,.rain{{display:none}}}}
"""


def render_sky(theme: Theme, layout: Layout, clouds: list[Cloud], edition: Edition, now: datetime) -> str:
    drifting = "".join(drifting_cloud(theme, layout, slot, face) for slot, face in zip(layout.slots, sky_faces(layout, clouds)))
    showers = rain(theme, layout) if now.month in MONSOON_MONTHS else ""
    top, middle, horizon = theme.sky
    width, height, title, tagline = layout.width, layout.height, layout.title, layout.tagline
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title">'
        f'<title id="title">Dinesh Karakambaka. Latest headline: {escape(edition.headline)}</title><style>{stylesheet(layout)}</style>'
        f'<defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="{top}"/><stop offset=".5" stop-color="{middle}"/><stop offset=".8" stop-color="{horizon}"/></linearGradient>'
        '<radialGradient id="glow"><stop stop-color="#ffc861" stop-opacity=".75"/><stop offset="1" stop-color="#ffc861" stop-opacity="0"/></radialGradient>'
        f'<clipPath id="frame"><rect width="{width}" height="{height}" rx="20"/></clipPath></defs>'
        f'<g clip-path="url(#frame)"><rect width="{width}" height="{height}" fill="url(#sky)"/>{sun_or_moon(theme, layout, now)}{showers}'
        f'<text class="display" x="{title.x}" y="{title.y}" font-size="{title.scale}" fill="{theme.text}">Dinesh Karakambaka</text>'
        f'<g class="sans" font-size="{tagline.scale}" fill="{theme.text}"><text x="{tagline.x}" y="{tagline.y}">I build AI agents, a developer newspaper,</text>'
        f'<text x="{tagline.x}" y="{tagline.y + tagline.scale * 1.35:.0f}">and a TV that understands Telugu.</text></g>'
        f"{news_cloud(theme, layout, edition)}{rising_puffs(theme, layout)}{drifting}{village(theme, layout)}"
        f"{lamps(theme, layout, len(clouds))}</g></svg>\n"
    )
