"""Update the profile: add waiting visitor clouds, get the latest headline and redraw the sky."""

import hashlib
import http.client
import json
import os
import re
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path

from art import DAY, DESKTOP, NIGHT, PHONE, PROJECT_LAMPS, render_sky
from models import MESSAGE_TEXT, Cloud, CloudMessage, Edition

SKY_DIR = Path(__file__).parent
CLOUDS_FILE = SKY_DIR / "clouds.json"
EDITION_FILE = SKY_DIR / "edition.json"
README_FILE = SKY_DIR.parent / "README.md"

PROFILE_URL = "https://github.com/dineshkrishna9999"
PAPER_URL = "https://dineshkrishna9999.github.io/meghasandesam/"
RSS_URL = PAPER_URL + "rss.xml"

ISSUE_PREFIX = "cloud:"
LOGIN_PATTERN = re.compile(r"[A-Za-z0-9-]{1,39}")
LISTED_VISITORS = 8
THANKS = f"Thank you. Your message joined the village at {PROFILE_URL}. The newest clouds cross the sky first."
UNKNOWN_CHOICE = f"That message is not on the list. Please choose one at {PROFILE_URL}"


def load_clouds() -> list[Cloud]:
    return [Cloud(c["login"], CloudMessage(c["message"]), c["issue"]) for c in json.loads(CLOUDS_FILE.read_text())]


def write_json(path: Path, data: object) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def apply_issues(clouds: list[Cloud], issues: list[dict]) -> tuple[list[Cloud], dict[int, str]]:
    """Add every waiting request. Each visitor keeps one cloud, from the newest request, and one lamp."""
    newest = {cloud.login.lower(): cloud for cloud in clouds}
    replies: dict[int, str] = {}
    for issue in issues:
        number, title = issue["number"], issue["title"].strip().lower()
        login = (issue["author"] or {}).get("login", "")
        if not title.startswith(ISSUE_PREFIX) or not LOGIN_PATTERN.fullmatch(login):
            continue
        choice = title.removeprefix(ISSUE_PREFIX).strip()
        if choice not in set(CloudMessage):
            replies[number] = UNKNOWN_CHOICE
            continue
        current = newest.get(login.lower())
        if current is None or number > current.issue:
            newest[login.lower()] = Cloud(login, CloudMessage(choice), number)
        replies[number] = THANKS
    return sorted(newest.values(), key=lambda cloud: cloud.issue, reverse=True), replies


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


def update_readme(clouds: list[Cloud], edition: Edition, version: str) -> None:
    headline = re.sub(r"([\\\[\]<>*_`~|&])", r"\\\1", edition.headline)
    visitors = ", ".join(f"[@{c.login}](https://github.com/{c.login}) ({MESSAGE_TEXT[c.message]})" for c in clouds[:LISTED_VISITORS])
    senders = "1 person" if len(clouds) == 1 else f"{len(clouds)} people"
    lit = f"**{PROJECT_LAMPS + len(clouds)} lamps are lit:** one for each of my {PROJECT_LAMPS} projects, and one for each sender ({senders} so far)."
    readme = README_FILE.read_text()
    readme = replace_section(readme, "headline", f"[{headline}]({edition.link})")
    # GitHub does not read Markdown on a line that starts with a comment, so this text needs its own paragraph.
    readme = replace_section(readme, "visitors", f"\n\n{lit} Latest clouds: {visitors}.\n\n")
    # GitHub caches an image by its address for minutes. A new address shows a new cloud at once.
    README_FILE.write_text(re.sub(r"(sky/[a-z]+-[a-z]+\.svg)(\?v=\w+)?", rf"\1?v={version}", readme))


def main() -> None:
    clouds = load_clouds()
    issues_file = os.environ.get("ISSUES_FILE")
    if issues_file:
        clouds, replies = apply_issues(clouds, json.loads(Path(issues_file).read_text()))
        write_json(CLOUDS_FILE, [asdict(cloud) for cloud in clouds])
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
    update_readme(clouds, edition, digest.hexdigest()[:10])


if __name__ == "__main__":
    main()
