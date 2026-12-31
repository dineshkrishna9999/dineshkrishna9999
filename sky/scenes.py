"""The scenes that visitors can direct. Each one fills a picture of 840 by 330.

Every animation lasts 6 seconds, or a whole part of 6 seconds. So a scene always starts at its first moment.
"""

from collections.abc import Callable

from models import Scene

WIDTH, HEIGHT = 840, 330
GROUND = 272
DARK = "#0b1020"


def backdrop(top: str, bottom: str, name: str) -> str:
    return (
        f'<linearGradient id="{name}" x2="0" y2="1"><stop stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>'
        f'<rect width="{WIDTH}" height="{HEIGHT}" fill="url(#{name})"/>'
    )


def falling(colours: tuple[str, ...], count: int) -> str:
    """Petals or paper, as a front-row audience throws them."""
    return "".join(
        f'<g transform="translate({(i * 197) % WIDTH} {-20 - (i * 53) % 60})"><path class="fall" style="animation-delay:-{(i * 7) % 30 / 10}s" d="M0 0q7-6 12 1q-6 7-12-1z" fill="{colours[i % len(colours)]}"/></g>'
        for i in range(count)
    )


def sun_rays(colour: str, count: int = 14) -> str:
    step = 360 / count
    return f'<g class="rays" fill="{colour}">' + "".join(f'<path d="M0 0L-34-620H34z" transform="rotate({i * step:.1f})"/>' for i in range(count)) + "</g>"


POINTING_ARM = '<path d="M9-60l34-8 2 8-34 14z"/>'


def person(colour: str, arm: str = "") -> str:
    """A small standing figure. The feet are at 0,0."""
    return f'<g fill="{colour}"><circle cy="-74" r="11"/><path d="M-13-61h26l5 34h-8v27h-8v-24h-4v24h-8v-27h-8z"/>{arm}</g>'


def hero() -> str:
    walker = (
        f'<g fill="{DARK}"><path d="M-17-186q17-20 35 0l-2 22q-15 16-31 0z"/><path d="M-20-184q6-22 26-19q18 1 14 21q-20-12-40-2z"/>'
        '<path d="M-38-146q38-16 76 0l9 72-15 4-8-40v42l12 68h-26l-10-58-10 58h-26l12-68v-42l-8 40-15-4z"/></g>'
        '<path class="shawl" d="M20-148q52-14 92 12q-34 2-48 22q-24-18-48-12z" fill="#e5383b"/>'
        '<path d="M-14-176h12v7h-12zM3-176h12v7H3zM-2-174h5" fill="#1d1d1d" stroke="#ffd166" stroke-width="1.5"/>'
        '<path class="glint" d="M14-182l2 8 8 2-8 2-2 8-2-8-8-2 8-2z" fill="#fff"/>'
    )
    dust = "".join(f'<circle class="dust" style="animation-delay:-{i * 0.5}s" cx="{(i - 3) * 62}" r="{26 + i % 3 * 9}"/>' for i in range(7))
    return (
        f'{backdrop("#7a1420", "#ff9d3c", "hero")}<g transform="translate(420 190)">{sun_rays("#ffc14d")}<circle r="104" fill="#ffe7a3"/></g>'
        f'<path d="M0 {GROUND}q210-22 420-6t420-4v80H0z" fill="#4a1420"/><g transform="translate(420 312)"><g class="arrive">{walker}</g></g>'
        f'<g transform="translate(420 312)" fill="#ffcf8a" opacity=".5">{dust}</g>{falling(("#ffd166", "#fff3c4", "#ff8fab"), 26)}'
    )


def song() -> str:
    flowers = "".join(
        f'<g transform="translate({12 + i * 41} {318 - (i % 3) * 15})"><g class="nod" style="animation-delay:-{i % 4 * 0.5}s"><path d="M0 0v-44" stroke="#2f7d3b" stroke-width="5"/>'
        '<circle cy="-54" r="17" fill="#ffc21a"/><circle cy="-54" r="17" fill="none" stroke="#ff9d00" stroke-width="6" stroke-dasharray="5 4"/><circle cy="-54" r="8" fill="#6b3a12"/></g></g>'
        for i in range(21)
    )
    notes = "".join(
        f'<g transform="translate({270 + i * 100} 150)"><path class="note" style="animation-delay:-{i * 0.75}s" d="M0 0v-34l20-6v32a8 6 0 1 1-4-5v-18l-12 4v27a8 6 0 1 1-4-5z" fill="#c2185b"/></g>' for i in range(4)
    )
    boy = person("#1f3b73", '<path d="M10-58l28-28 6 5-26 34z"/><path d="M-10-58l-26-20-5 6 24 28z"/>')
    girl = (
        '<g fill="#c2185b"><circle cy="-72" r="10" fill="#5b2a1c"/><path d="M-9-74q9-18 19-1q9 24 3 34q-3-22-10-28z" fill="#1c0f0a"/><path d="M-10-60h20l4 22 14 38h-56l14-38z"/>'
        '<path d="M8-58l28-22 5 6-25 27z" fill="#5b2a1c"/><path class="shawl" d="M8-56q34 2 48 24q-22-4-28 8q-6-16-22-16z" fill="#ffb703"/></g>'
    )
    return (
        f'{backdrop("#5cc8ff", "#fff1c1", "song")}<circle cx="700" cy="74" r="40" fill="#fff7d1"/>'
        '<path d="M0 220Q160 120 330 196T640 170T840 206V330H0z" fill="#7cc47f"/><path d="M0 250Q220 196 430 238T840 232V330H0z" fill="#4e9f57"/>'
        f'{notes}<g transform="translate(362 282) scale(1.5)"><g class="dance">{boy}</g></g><g transform="translate(482 282) scale(1.5)"><g class="dance back">{girl}</g></g>{flowers}'
    )


def buffalo() -> str:
    animal = (
        '<path d="M-66-40h17V6h-17zM52-40h17V6H52z" fill="#0c0b10"/>'
        '<g fill="#1c1b22"><path d="M-104-92q10-28 60-26q70-12 128 4q26 6 26 44q2 26-8 36v36h-18v-36q-60 14-116 2v34h-18v-40q-46-2-54-54z"/>'
        '<path d="M-90-98q-34-16-52 2q-16 20-10 42q8 14 26 8q30-8 42-26z"/></g>'
        '<path d="M-118-102q-10-34 34-34M-132-98q-40-12-24-44" fill="none" stroke="#5a5560" stroke-width="9" stroke-linecap="round"/>'
        '<g class="blink"><circle cx="-128" cy="-82" r="5" fill="#fff"/><circle cx="-129" cy="-81" r="2.6"/></g><path class="chew" d="M-150-58q10 8 22 2" fill="none" stroke="#6c6572" stroke-width="4" stroke-linecap="round"/>'
        '<g transform="translate(108 -88)"><path class="tail" d="M0 0q22 20 12 58l8 14-14-6q8-42-12-58z" fill="#1c1b22"/></g>'
    )
    car = (
        '<path d="M-118-28q0-30 34-34l24-34q6-8 18-8h62q12 0 20 10l26 32q46 2 48 34v14h-232z" fill="#fff5dc"/>'
        '<path d="M-52-64l16-26h32v26zM8-64v-26h26q8 0 12 6l16 20z" fill="#6fb7d6"/><path d="M-118-30h232" stroke="#c9b27c" stroke-width="4"/>'
        '<g fill="#22232b"><circle cx="-70" cy="-12" r="21"/><circle cx="66" cy="-12" r="21"/></g><g fill="#c9c9cf"><circle cx="-70" cy="-12" r="9"/><circle cx="66" cy="-12" r="9"/></g><circle cx="106" cy="-38" r="7" fill="#ffd166"/>'
    )
    return (
        f'{backdrop("#8fd3f4", "#fdf2d0", "road")}<path d="M0 206Q200 150 420 196T840 176V330H0z" fill="#86b86b"/><path d="M0 238H840V330H0z" fill="#6b6570"/>'
        '<path d="M0 284H840" stroke="#f4e9c8" stroke-width="6" stroke-dasharray="46 34"/>'
        f'<g transform="translate(210 306) scale(1.12)"><g class="jolt">{car}</g></g><g transform="translate(600 310) scale(1.3)">{animal}</g>'
        '<g transform="translate(320 128)"><g class="honk"><path d="M-84-30q0-22 24-22h120q24 0 24 22v22q0 22-24 22H-34l-34 26 8-26q-24 0-24-22z" fill="#fff" stroke="#e5383b" stroke-width="5"/>'
        '<text class="film" y="-2" text-anchor="middle" font-size="42" fill="#e5383b">పాం పాం!</text></g></g>'
    )


def power_cut() -> str:
    places = (210, 330, 500, 640)
    family = "".join(f'<g transform="translate({x} 330) scale({1.35 if i % 2 else 1.6})"><circle cy="-62" r="19"/><path d="M-32 0q0-44 32-44t32 44z"/></g>' for i, x in enumerate(places))
    eyes = "".join(
        f'<g transform="translate({x} {330 - (84 if i % 2 else 99)})"><g class="blink" style="animation-delay:-{i * 0.7}s"><ellipse cx="-9" rx="7" ry="9"/><ellipse cx="9" rx="7" ry="9"/>'
        '<circle cx="-7" cy="1" r="3.4" fill="#000"/><circle cx="11" cy="1" r="3.4" fill="#000"/></g></g>'
        for i, x in enumerate(places)
    )
    return (
        f'<rect width="{WIDTH}" height="{HEIGHT}" fill="#f3d9a4"/><path d="M0 0H840V26H0z" fill="#b98a4e"/><rect x="60" y="70" width="110" height="96" fill="#8ecdf0" stroke="#8a5a2b" stroke-width="8"/>'
        '<rect x="300" y="56" width="240" height="140" rx="8" fill="#20242f"/><rect class="tv" x="312" y="68" width="216" height="116" fill="#ff7b54"/><path d="M402 104l42 22-42 22z" fill="#fff"/>'
        '<path d="M690 0v44" stroke="#5b4630" stroke-width="4"/><circle cx="690" cy="58" r="16" fill="#fff6b0"/>'
        f'<g fill="#3a2740">{family}</g><rect class="blackout" width="{WIDTH}" height="{HEIGHT}" fill="#04050b"/>'
        f'<g class="in-dark" fill="#fff">{eyes}</g>'
        '<g class="lamp-lit"><circle cx="420" cy="280" r="190" fill="url(#warm)"/><path d="M420 246q14 18 0 34q-14-14 0-34z" fill="#ffd36b"/><path d="M394 280h52q-4 24-26 24t-26-24z" fill="#c8693f"/></g>'
    )


def rain_fight() -> str:
    drops = "".join(f'<path class="shower" style="animation-delay:-{(i * 37) % 10 / 10}s" d="M{(i * 131) % 960} {-60 - (i * 71) % 90}l-8 34"/>' for i in range(60))
    rivals = "".join(
        f'<g transform="translate({x} 300) scale({-side} 1)"><g class="{"thrown-left" if side < 0 else "thrown-right"}"><g transform="scale(1.35)">'
        f'{person("#6f86c9", POINTING_ARM)}</g></g></g>'
        for x, side in ((190, -1), (270, -1), (580, 1), (660, 1))
    )
    fighter = (
        '<g fill="#05070f" stroke="#e5383b" stroke-width="1.6"><path d="M-14-158q14-16 28 0l-2 18q-12 12-24 0z"/><path d="M-30-126q30-14 60 0l14 126h-88z"/>'
        '<path d="M22-122l30-52 9 5-26 62z"/></g><path d="M56-262v96" stroke="#05070f" stroke-width="5"/><path d="M-34-206q14-62 90-62t90 62q-16-14-30 0q-14-14-30 0q-15-14-30 0q-15-14-30 0q-15-14-30 0q-14-14-30 0z" fill="#8f1420"/>'
    )
    return (
        f'{backdrop("#04060f", "#1b2a52", "storm")}<circle cx="420" cy="170" r="200" fill="url(#red)"/>'
        '<g fill="#0a1024"><path d="M0 110h90v-34h70v60h60v166H0zM620 136h70V70h80v40h70v192H620z"/></g><path d="M0 280H840V330H0z" fill="#0b1530"/><path d="M330 306h180M250 318h90M520 316h110" stroke="#e5383b" stroke-width="4" opacity=".45"/>'
        f'{rivals}<g transform="translate(420 312)">{fighter}</g><g stroke="#a9c3ff" stroke-width="2.5" opacity=".55">{drops}</g><rect class="lightning" width="{WIDTH}" height="{HEIGHT}" fill="#dfe8ff"/>'
    )


def train() -> str:
    coaches = "".join(
        f'<g transform="translate({-176 * i} 0)"><rect x="-172" y="-62" width="164" height="54" rx="5" fill="#1f4e8c"/><path d="M-172-24h164" stroke="#ffd166" stroke-width="4"/>'
        + "".join(f'<rect x="{-160 + 30 * w}" y="-52" width="20" height="18" fill="#ffe7a3"/>' for w in range(5))
        + '<circle cx="-140" cy="-6" r="8"/><circle cx="-40" cy="-6" r="8"/></g>'
        for i in range(4)
    )
    engine = '<path d="M0-8v-62h52v20h66q22 4 24 42z" fill="#a4161a"/><rect x="10" y="-60" width="30" height="20" fill="#ffe7a3"/><path d="M92-50v-24h18v24z" fill="#3b0d10"/><circle cx="26" cy="-6" r="9"/><circle cx="66" cy="-6" r="9"/><circle cx="108" cy="-6" r="9"/><circle cx="140" cy="-28" r="7" fill="#fff3b0"/>'
    smoke = "".join(f'<g transform="translate(100 -84)"><circle class="smoke" style="animation-delay:-{i * 0.5}s" r="13"/></g>' for i in range(6))
    piers = "".join(f'<path d="M{x} 214h34l8 116h-50z"/>' for x in range(40, 840, 150))
    waving = person(DARK, '<path d="M9-60l20-34 7 4-18 38z"/><g transform="translate(32 -94)"><path class="shawl" d="M0 0q18-10 34 2q-14 4-16 14q-10-8-18-8z" fill="#fff"/></g>')
    return (
        f'{backdrop("#3d2c6b", "#ffb26b", "dusk")}<circle cx="590" cy="150" r="58" fill="#ffe3a0"/><path d="M0 196Q180 120 360 176T840 150V330H0z" fill="#7b4a78"/><path d="M0 286H840V330H0z" fill="#4c3a73"/>'
        '<path d="M520 300h140M548 314h84" stroke="#ffe3a0" stroke-width="4" opacity=".6"/>'
        f'<g fill="#2a1c3f"><path d="M0 200H840V216H0z"/>{piers}</g><g transform="translate(0 200)"><g class="cross">{coaches}{engine}<g fill="#f6e6ef" opacity=".7">{smoke}</g></g></g>'
        f'<path d="M0 330q70-56 190-34l30 34z" fill="#1c1330"/><g transform="translate(110 302) scale(1.15)">{waving}</g>'
    )


def wedding() -> str:
    bulbs = "".join(f'<circle class="bulb" style="animation-delay:-{i % 4 * 0.5}s" cx="{i * 28}" cy="{26 + 22 * abs((i % 10) - 5) / 5:.0f}" r="6" fill="{("#ffd166", "#ff5d8f", "#6be3c1")[i % 3]}"/>' for i in range(31))
    fireworks = "".join(
        f'<g transform="translate({x} {y})"><g class="burst" style="animation-delay:-{delay}s" stroke="{colour}" stroke-width="4" stroke-linecap="round">' + "".join(f'<path d="M0-22v-34" transform="rotate({a})"/>' for a in range(0, 360, 30)) + "</g></g>"
        for x, y, delay, colour in ((130, 116, 0, "#ffd166"), (700, 104, 1, "#ff8fab"), (610, 150, 2, "#8be9ff"))
    )
    garland = "".join(f'<circle cx="{-128 + 16 * i}" cy="{-168 + 12 * (1 - abs(i % 4 - 2) / 2):.0f}" r="8" fill="{"#ff9100" if i % 2 else "#ffd60a"}"/>' for i in range(17))
    drummers = "".join(
        f'<g transform="translate({x} 306) scale(1.35)"><g class="dance" style="animation-delay:-{delay}s">{person("#ffe8d6")}<path d="M-26-46h52l5 11-5 11h-52l-5-11z" fill="#b5541c" stroke="#ffd166" stroke-width="2"/></g></g>' for x, delay in ((170, 0), (250, 0.5), (590, 0.5), (670, 0))
    )
    return (
        f'{backdrop("#1a1147", "#7b2d63", "night")}{fireworks}<path d="M0 278H840V330H0z" fill="#3b1538"/>'
        f'<g transform="translate(420 300)"><path d="M-140-150L0-218 140-150z" fill="#c1121f"/><path d="M-132-152h16V0h-16zM116-152h16V0h-16z" fill="#ffd166"/><path d="M-116-150H116V0H-116z" fill="#5a1a3a"/>{garland}'
        f'<g transform="translate(-32 0) scale(1.35)">{person("#fff8e7")}</g><g transform="translate(34 0) scale(1.35)"><path d="M-10-60h20l4 22 12 38h-52l12-38z" fill="#e5383b"/><circle cy="-72" r="10" fill="#8a5234"/><path d="M-11-72q11-20 22 0l3 22q-6-20-14-24q-6 0-11 2z" fill="#ffd166"/></g></g>'
        f'{drummers}<path d="M0 26H840" stroke="#2b1b4d" stroke-width="2"/>{bulbs}{falling(("#ffd166", "#ff8fab", "#fff"), 24)}'
    )


def interval() -> str:
    return (
        f'<rect width="{WIDTH}" height="{HEIGHT}" fill="#7f0f1d"/><g transform="translate(420 165)">{sun_rays("#c1121f")}'
        '<g class="stamp"><text class="film" y="8" text-anchor="middle" font-size="116" fill="#ffd166" stroke="#2b0508" stroke-width="10" paint-order="stroke">విశ్రాంతి</text>'
        '<text class="display" y="92" text-anchor="middle" font-size="58" fill="#fff" letter-spacing="8">INTERVAL</text></g></g>'
        '<g transform="translate(96 296)"><path d="M-28-58h56l-9 58h-38z" fill="#fff3dc"/><path d="M-26-44h52l-2 13h-48z" fill="#a0522d"/><g fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".8"><path class="note" d="M-10-68q-8-14 2-26"/><path class="note" style="animation-delay:-1.5s" d="M10-68q-8-14 2-26"/></g></g>'
        '<g transform="translate(744 296)"><path d="M-46 0L0-66 46 0z" fill="#e09f3e" stroke="#9c5f17" stroke-width="5" stroke-linejoin="round"/></g>'
    )


DRAWINGS: dict[Scene, Callable[[], str]] = {
    Scene.HERO: hero,
    Scene.SONG: song,
    Scene.BUFFALO: buffalo,
    Scene.POWER_CUT: power_cut,
    Scene.RAIN_FIGHT: rain_fight,
    Scene.TRAIN: train,
    Scene.WEDDING: wedding,
    Scene.INTERVAL: interval,
}

STYLE = """
.fall{animation:fall 3s linear infinite}.rays{animation:turn 6s linear infinite}.shawl{animation:flutter 1s ease-in-out infinite alternate}
.arrive{animation:arrive 6s ease-out infinite}.glint{animation:glint 6s linear infinite;transform-box:fill-box;transform-origin:center}
.dust{animation:dust 3s ease-out infinite}.nod{animation:nod 1s ease-in-out infinite alternate}.dance{animation:dance .5s ease-in-out infinite alternate}
.dance.back{animation-direction:alternate-reverse}.note{animation:note 3s ease-out infinite}.jolt{animation:jolt .5s ease-in-out infinite alternate}
.honk{animation:honk 1.5s ease-out infinite}.blink{animation:blink 3s linear infinite;transform-box:fill-box;transform-origin:center}
.chew{animation:chew 1s ease-in-out infinite alternate}.tail{animation:nod 1s ease-in-out infinite alternate}.tv{animation:tv 1.5s steps(1) infinite}
.blackout{animation:blackout 6s linear infinite}.in-dark{animation:in-dark 6s linear infinite}.lamp-lit{animation:lamp-lit 6s linear infinite}
.shower{animation:shower 1s linear infinite}.lightning{opacity:0;animation:lightning 6s linear infinite}
.thrown-left{animation:thrown-left 6s ease-out infinite}.thrown-right{animation:thrown-right 6s ease-out infinite}
.cross{animation:cross 6s linear infinite}.smoke{animation:smoke 3s ease-out infinite}.bulb{animation:bulb 1s ease-in-out infinite alternate}
.burst{animation:burst 3s ease-out infinite}.stamp{animation:stamp 6s ease-out infinite}
@keyframes fall{to{transform:translate(50px,430px) rotate(320deg)}}@keyframes turn{to{transform:rotate(51.43deg)}}
@keyframes flutter{from{transform:rotate(-5deg)}to{transform:rotate(7deg) scaleX(1.08)}}
@keyframes arrive{0%{transform:scale(.5)}70%,100%{transform:scale(1.36)}}@keyframes glint{0%,62%{transform:scale(0)}70%{transform:scale(1.5) rotate(40deg)}80%,100%{transform:scale(0) rotate(90deg)}}
@keyframes dust{from{transform:translateY(20px);opacity:.9}to{transform:translateY(-34px);opacity:0}}@keyframes nod{from{transform:rotate(-7deg)}to{transform:rotate(7deg)}}
@keyframes dance{from{transform:rotate(-8deg)}to{transform:rotate(8deg) translateY(-7px)}}@keyframes note{from{transform:none;opacity:0}20%{opacity:1}to{transform:translate(24px,-120px);opacity:0}}
@keyframes jolt{to{transform:translate(9px,-3px)}}@keyframes honk{0%{transform:scale(.2);opacity:0}18%,70%{transform:none;opacity:1}100%{opacity:0}}
@keyframes blink{0%,88%,100%{transform:none}94%{transform:scaleY(.08)}}@keyframes chew{to{transform:translate(5px,3px)}}
@keyframes tv{0%{fill:#ff7b54}33%{fill:#5cc8ff}66%{fill:#8be0a4}}@keyframes blackout{0%,36%{opacity:0}37%,62%{opacity:1}70%,100%{opacity:.72}}
@keyframes in-dark{0%,44%{opacity:0}48%,100%{opacity:1}}@keyframes lamp-lit{0%,62%{opacity:0}68%,100%{opacity:1}}
@keyframes shower{to{transform:translate(-110px,470px)}}@keyframes lightning{0%,44%{opacity:0}45%{opacity:.95}48%{opacity:.1}50%{opacity:.8}58%,100%{opacity:0}}
@keyframes thrown-left{0%{transform:none}44%{transform:translateX(26px)}72%,100%{transform:translate(-190px,-120px) rotate(-150deg);opacity:0}}
@keyframes thrown-right{0%{transform:none}44%{transform:translateX(26px)}72%,100%{transform:translate(-190px,-120px) rotate(-150deg);opacity:0}}
@keyframes cross{from{transform:translateX(-170px)}to{transform:translateX(1560px)}}@keyframes smoke{from{transform:none;opacity:1}to{transform:translate(-150px,-70px) scale(3);opacity:0}}
@keyframes bulb{from{opacity:.35}to{opacity:1}}@keyframes burst{0%{transform:scale(.1);opacity:0}20%{opacity:1}100%{transform:scale(1.7);opacity:0}}
@keyframes stamp{0%{transform:scale(3.4) rotate(-9deg);opacity:0}9%{transform:scale(.94);opacity:1}13%,100%{transform:none;opacity:1}}
"""
