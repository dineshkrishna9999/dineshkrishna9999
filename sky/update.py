"""Update the profile: add waiting clouds and film scenes, get the latest headline, and redraw the sky and the film."""

import hashlib
import http.client
import json
import os
import re
import urllib.request
import xml.etree.ElementTree as ET
from collections.abc import Iterator
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path

from art import DAY, DESKTOP, NIGHT, PHONE, PROJECT_LAMPS, render_sky
from film import PILOT, render_film
from models import MESSAGE_TEXT, SCENE_TITLE, Cloud, CloudMessage, Edition, Scene, Shot

SKY_DIR = Path(__file__).parent
CLOUDS_FILE = SKY_DIR / "clouds.json"
EDITION_FILE = SKY_DIR / "edition.json"
SCENES_FILE = SKY_DIR / "scenes.json"
FILM_FILE = SKY_DIR / "film.svg"
README_FILE = SKY_DIR.parent / "README.md"

PROFILE_URL = "https://github.com/dineshkrishna9999"
PAPER_URL = "https://dineshkrishna9999.github.io/meghasandesam/"
RSS_URL = PAPER_URL + "rss.xml"

CLOUD_PREFIX = "cloud:"
SCENE_PREFIX = "scene:"
LOGIN_PATTERN = re.compile(r"[A-Za-z0-9-]{1,39}")
LISTED_VISITORS = 8
THANKS = f"Thank you. Your message joined the village at {PROFILE_URL}. The newest clouds cross the sky first."
SCENE_THANKS = f"Cut! Your scene is in the film at {PROFILE_URL}, with your name on the screen. You also have a seat in the front row."
UNKNOWN_CHOICE = f"That choice is not on the list. Please choose one at {PROFILE_URL}"


def load_clouds() -> list[Cloud]:
    return [Cloud(c["login"], CloudMessage(c["message"]), c["issue"]) for c in json.loads(CLOUDS_FILE.read_text())]


def load_shots() -> list[Shot]:
    return [Shot(s["login"], Scene(s["scene"]), s["number"], s["issue"]) for s in json.loads(SCENES_FILE.read_text())]


def write_json(path: Path, data: object) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def waiting_requests(issues: list[dict], prefix: str) -> Iterator[tuple[int, str, str]]:
    """Give the number, the visitor and the choice of each request, oldest first."""
    for issue in sorted(issues, key=lambda issue: issue["number"]):
        title = issue["title"].strip().lower()
        login = (issue["author"] or {}).get("login", "")
        if title.startswith(prefix) and LOGIN_PATTERN.fullmatch(login):
            yield issue["number"], login, title.removeprefix(prefix).strip()


def apply_clouds(clouds: list[Cloud], issues: list[dict]) -> tuple[list[Cloud], dict[int, str]]:
    """Add every waiting request. Each visitor keeps one cloud, from the newest request, and one lamp."""
    newest = {cloud.login.lower(): cloud for cloud in clouds}
    replies: dict[int, str] = {}
    for number, login, choice in waiting_requests(issues, CLOUD_PREFIX):
        if choice not in set(CloudMessage):
            replies[number] = UNKNOWN_CHOICE
            continue
        current = newest.get(login.lower())
        if current is None or number > current.issue:
            newest[login.lower()] = Cloud(login, CloudMessage(choice), number)
        replies[number] = THANKS
    return sorted(newest.values(), key=lambda cloud: cloud.issue, reverse=True), replies


def apply_scenes(shots: list[Shot], issues: list[dict]) -> tuple[list[Shot], dict[int, str]]:
    """Add every waiting scene to the end of the film. Each visitor keeps one scene, so nobody can fill the film alone."""
    film = {shot.login.lower(): shot for shot in shots}
    next_number = max(shot.number for shot in [*PILOT, *shots]) + 1
    last_issue = max((shot.issue for shot in shots), default=0)
    replies: dict[int, str] = {}
    for number, login, choice in waiting_requests(issues, SCENE_PREFIX):
        if choice not in set(Scene):
            replies[number] = UNKNOWN_CHOICE
            continue
        # A scene that is already in the film only needs its reply again.
        if number > last_issue:
            film[login.lower()] = Shot(login, Scene(choice), next_number, number)
            next_number += 1
        replies[number] = SCENE_THANKS
    return sorted(film.values(), key=lambda shot: shot.number), replies


def fetch_edition() -> Edition:
    with urllib.request.urlopen(RSS_URL, timeout=20) as response:
        item = ET.fromstring(response.read()).find("channel/item")
    if item is None:
        raise ValueError("the feed has no editions")
    date, _, headline = " ".join(item.findtext("title", "").split()).partition(": ")
    link = item.findtext("link", "").strip()
    if not headline:
        raise ValueError("the edition title has an unexpected format")
    if not re.fullmatch(re.escape(PAPER_URL) + r"[\w/-]*", link):
        raise ValueError("the edition link does not belong to the newspaper")
    return Edition(date, headline, link)


def latest_edition() -> Edition:
    """Fall back to the saved edition, so a newspaper outage never blocks a visitor."""
    try:
        edition = fetch_edition()
    except (OSError, http.client.HTTPException, ET.ParseError, ValueError) as error:
        print(f"::warning::Using the saved edition: {error}")
        return Edition(**json.loads(EDITION_FILE.read_text()))
    write_json(EDITION_FILE, asdict(edition))
    return edition


def replace_section(readme: str, name: str, content: str) -> str:
    start, end = f"<!-- {name} starts -->", f"<!-- {name} ends -->"
    before, _, rest = readme.partition(start)
    _, found_end, after = rest.partition(end)
    if not found_end:
        raise ValueError(f"README.md has no {name} section")
    return f"{before}{start}{content}{end}{after}"


def update_readme(clouds: list[Cloud], shots: list[Shot], edition: Edition, sky_version: str, film_version: str) -> None:
    headline = re.sub(r"([\\\[\]<>*_`~|&])", r"\\\1", edition.headline)
    visitors = ", ".join(f"[@{c.login}](https://github.com/{c.login}) ({MESSAGE_TEXT[c.message]})" for c in clouds[:LISTED_VISITORS])
    senders = "1 person" if len(clouds) == 1 else f"{len(clouds)} people"
    lit = f"**{PROJECT_LAMPS + len(clouds)} lamps are lit:** one for each of my {PROJECT_LAMPS} projects, and one for each sender ({senders} so far)."
    credits = ", ".join(f"[@{s.login}](https://github.com/{s.login}) ({SCENE_TITLE[s.scene][1]})" for s in reversed(shots[-LISTED_VISITORS:]))
    readme = README_FILE.read_text()
    readme = replace_section(readme, "directors", f"\n\n**Newest directors:** {credits}.\n\n" if credits else "")
    readme = replace_section(readme, "headline", f"[{headline}]({edition.link})")
    # GitHub does not read Markdown on a line that starts with a comment, so this text needs its own paragraph.
    readme = replace_section(readme, "visitors", f"\n\n{lit} Latest clouds: {visitors}.\n\n")
    # GitHub caches an image by its address for minutes. A new address shows a new cloud at once.
    readme = re.sub(r"(sky/[a-z]+-[a-z]+\.svg)(\?v=\w+)?", rf"\1?v={sky_version}", readme)
    README_FILE.write_text(re.sub(r"(sky/film\.svg)(\?v=\w+)?", rf"\1?v={film_version}", readme))


def main() -> None:
    clouds, shots = load_clouds(), load_shots()
    issues_file = os.environ.get("ISSUES_FILE")
    if issues_file:
        issues = json.loads(Path(issues_file).read_text())
        clouds, cloud_replies = apply_clouds(clouds, issues)
        shots, scene_replies = apply_scenes(shots, issues)
        replies = cloud_replies | scene_replies
        write_json(CLOUDS_FILE, [asdict(cloud) for cloud in clouds])
        write_json(SCENES_FILE, [asdict(shot) for shot in shots])
        Path(os.environ["REPLIES_FILE"]).write_text("".join(f"{number}\t{reply}\n" for number, reply in replies.items()))
    edition = latest_edition()
    # Midnight, so the moon moves once a day and a run without news makes no commit.
    now = datetime.now(UTC).replace(hour=0, minute=0, second=0, microsecond=0)
    digest = hashlib.sha256()
    for layout in (DESKTOP, PHONE):
        for theme in (DAY, NIGHT):
            svg = render_sky(theme, layout, clouds, edition, now)
            digest.update(svg.encode())
            (SKY_DIR / f"{layout.name}-{theme.name}.svg").write_text(svg)
    film = render_film(shots)
    FILM_FILE.write_text(film)
    update_readme(clouds, shots, edition, digest.hexdigest()[:10], hashlib.sha256(film.encode()).hexdigest()[:10])


if __name__ == "__main__":
    main()
