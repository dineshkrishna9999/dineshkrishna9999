"""The movie that never ends. Visitors direct the scenes, and a village cinema plays the newest ones in a loop."""

from html import escape

from art import NIGHT, Placement, fitted_size, font_face, palm
from models import SCENE_TITLE, Scene, Shot
from scenes import DRAWINGS
from scenes import HEIGHT as PICTURE_HEIGHT
from scenes import STYLE as SCENE_STYLE
from scenes import WIDTH as PICTURE_WIDTH

WIDTH, HEIGHT = 960, 640
SCREEN_X, SCREEN_Y, SCREEN_HEIGHT = 60, 48, 424
SECONDS = 6
SHOTS_IN_LOOP = 6
FRONT_ROW = 12
OWNER = "dineshkrishna9999"
# The film starts with these. The scenes of visitors push them out.
PILOT = [Shot(OWNER, scene, number, 0) for number, scene in enumerate((Scene.HERO, Scene.BUFFALO, Scene.POWER_CUT, Scene.TRAIN), start=1)]


def slide(index: int, count: int, content: str, is_still: bool = False) -> str:
    """Show one part of the film in its own 6 seconds. The still slide is for people who turn animations off."""
    return f'<g class="slide{" still" if is_still else ""}" style="animation-delay:-{(count - index) * SECONDS}s">{content}</g>'


def opening(directors: int) -> str:
    people = "1 person" if directors == 1 else f"{directors} people"
    return (
        f'<rect width="{PICTURE_WIDTH}" height="{SCREEN_HEIGHT}" fill="#170a12"/><circle cx="420" cy="200" r="330" fill="url(#warm)" opacity=".6"/><g text-anchor="middle">'
        '<text class="film" x="420" y="182" font-size="84" fill="#ffd166">అంతం లేని సినిమా</text><text class="display" x="420" y="254" font-size="50" fill="#fff">The Movie That Never Ends</text>'
        f'<text class="sans" x="420" y="318" font-size="30" fill="#ffc9b5">Directed by {people} on GitHub</text></g>'
    )


def ending() -> str:
    return (
        f'<rect width="{PICTURE_WIDTH}" height="{SCREEN_HEIGHT}" fill="#170a12"/><circle cx="420" cy="200" r="330" fill="url(#red)" opacity=".7"/><g text-anchor="middle">'
        '<g transform="translate(420 200)"><text class="film stamp" font-size="124" fill="#ffd166">ఇంకా ఉంది</text></g><text class="display" x="420" y="276" font-size="44" fill="#fff">To be continued</text>'
        '<text class="sans" x="420" y="336" font-size="30" fill="#ffc9b5">The next scene is yours</text></g>'
    )


def shot_picture(shot: Shot) -> str:
    telugu, english = SCENE_TITLE[shot.scene]
    credit = f"Directed by @{shot.login}"
    return (
        f'<svg width="{PICTURE_WIDTH}" height="{PICTURE_HEIGHT}">{DRAWINGS[shot.scene]()}</svg><rect y="{PICTURE_HEIGHT}" width="{PICTURE_WIDTH}" height="{SCREEN_HEIGHT - PICTURE_HEIGHT}" fill="#0a0709"/>'
        f'<text class="film" x="26" y="370" font-size="31" fill="#ffd166">{telugu}</text><text class="sans" x="814" y="369" font-size="26" text-anchor="end" fill="#e9dfe4">Scene {shot.number}: {english}</text>'
        f'<text class="sans" x="26" y="409" font-size="{fitted_size(credit, 29, 780)}" font-weight="700" fill="#fff">{escape(credit)}</text>'
    )


def cinema() -> str:
    """The open-air cinema around the screen."""
    stars = "".join(f'<circle class="star" style="animation-delay:-{i % 6}s" cx="{i * 0.7548776662 % 1 * WIDTH:.0f}" cy="{i * 0.569840291 % 1 * 470:.0f}" r="{1 + i % 3 * 0.5}"/>' for i in range(60))
    flags = "".join(f'<path d="M{8 + i * 38} {16 + 12 * (1 - abs(i % 6 - 3) / 3):.0f}h26l-13 24z" fill="{("#ff5d8f", "#ffd166", "#3ddc97", "#5cc8ff")[i % 4]}"/>' for i in range(25))
    return (
        f'<rect width="{WIDTH}" height="{HEIGHT}" fill="url(#evening)"/><g fill="#fff">{stars}</g>{palm(NIGHT, Placement(26, 560, 1.25))}{palm(NIGHT, Placement(938, 566, 1.35))}'
        f'<path d="M0 528Q240 500 480 516T960 510V640H0z" fill="#1a2350"/><g stroke="#8a5a2b" stroke-width="12" stroke-linecap="round"><path d="M48 34V548M912 34V548"/></g>'
        f'<path class="beam" d="M480 660L60 {SCREEN_Y + SCREEN_HEIGHT}H900z" fill="#fff6d8"/>'
        f'<rect x="{SCREEN_X - 8}" y="{SCREEN_Y - 8}" width="{PICTURE_WIDTH + 16}" height="{SCREEN_HEIGHT + 16}" fill="#f6efe2"/><g>{flags}</g>'
    )


def audience(directors: int) -> str:
    """Every director gets a seat in the front row, with a marigold garland."""
    back = "".join(f'<g transform="translate({30 + i * 60} {526 + i % 3 * 6})"><circle r="17"/><path d="M-27 80q0-64 27-64t27 64z"/></g>' for i in range(16))
    front = ""
    for i in range(FRONT_ROW):
        # The seats fill from the middle.
        order = abs(2 * i - FRONT_ROW + 1) - (i >= FRONT_ROW / 2)
        garland = '<path d="M-20 34q20 26 40 0" fill="none" stroke="#ff9100" stroke-width="8" stroke-dasharray="7 3"/>' if order < directors else ""
        front += f'<g transform="translate({40 + i * 80} {566 + i % 2 * 8})"><g class="cheer" style="animation-delay:-{i % 5 * 0.4}s"><circle r="23"/><path d="M-38 90q0-72 38-72t38 72z"/>{garland}</g></g>'
    return f'<g fill="#10183a" stroke="#4f63a8" stroke-width="1.5">{back}</g><g fill="#070b1d" stroke="#8ba3e6" stroke-width="1.8">{front}</g>'


def stylesheet(count: int) -> str:
    share = 100 / count
    return f"""
{font_face("Sky Display", "display.woff2")}{font_face("Sky Film", "film.woff2")}
.display{{font-family:'Sky Display',Georgia,serif}}.film{{font-family:'Sky Film',sans-serif;font-weight:700}}.sans{{font-family:-apple-system,'Segoe UI',Helvetica,Arial,sans-serif}}
.slide{{opacity:0;animation:slide {count * SECONDS}s linear infinite}}.still{{opacity:1}}.star{{animation:star 3s ease-in-out infinite alternate}}
.cheer{{animation:cheer 1s ease-in-out infinite alternate}}.beam{{animation:beam .5s steps(2) infinite}}
@keyframes slide{{0%{{opacity:0}}{share * 0.05:.3f}%,{share * 0.96:.3f}%{{opacity:1}}{share:.3f}%,100%{{opacity:0}}}}
@keyframes star{{from{{opacity:.3}}to{{opacity:1}}}}@keyframes cheer{{to{{transform:translateY(-5px)}}}}@keyframes beam{{from{{opacity:.14}}to{{opacity:.2}}}}{SCENE_STYLE}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.fall,.glint,.shower,.smoke,.burst,.note,.blackout,.in-dark,.lamp-lit{{display:none}}.cross{{transform:translateX(620px)}}}}
"""


def render_film(visitor_shots: list[Shot]) -> str:
    """Draw the film. The shots are in the order of their numbers."""
    loop = [*PILOT, *visitor_shots][-SHOTS_IN_LOOP:]
    directors = len({shot.login.lower() for shot in [*PILOT, *visitor_shots]})
    count = len(loop) + 2
    slides = [slide(0, count, opening(directors))]
    slides += [slide(i, count, shot_picture(shot), is_still=shot is loop[-1]) for i, shot in enumerate(loop, start=1)]
    slides.append(slide(count - 1, count, ending()))
    names = ", ".join(f"{SCENE_TITLE[shot.scene][1]} by {shot.login}" for shot in loop)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="title"><title id="title">{escape(f"The movie that never ends. Now showing: {names}")}</title>'
        f'<style>{stylesheet(count)}</style><defs><linearGradient id="evening" x2="0" y2="1"><stop stop-color="#070d26"/><stop offset="1" stop-color="#3b3270"/></linearGradient>'
        '<radialGradient id="warm"><stop stop-color="#ffb545" stop-opacity=".7"/><stop offset="1" stop-color="#ffb545" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="red"><stop stop-color="#e5383b" stop-opacity=".75"/><stop offset="1" stop-color="#e5383b" stop-opacity="0"/></radialGradient>'
        f'<clipPath id="frame"><rect width="{WIDTH}" height="{HEIGHT}" rx="20"/></clipPath></defs><g clip-path="url(#frame)">{cinema()}'
        f'<svg x="{SCREEN_X}" y="{SCREEN_Y}" width="{PICTURE_WIDTH}" height="{SCREEN_HEIGHT}">{"".join(slides)}</svg>{audience(directors)}</g></svg>\n'
    )
