
import json
import random
import urllib.error
import urllib.request
from pathlib import Path


README = Path("README.md")
START = "<!-- XKCD_START -->"
END = "<!-- XKCD_END -->"


def fetch_json(url: str) -> dict:
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "GitHub-Profile-XKCD/1.0"},
    )
    with urllib.request.urlopen(request, timeout=15) as response:
        return json.load(response)


def get_random_comic() -> dict:
    latest = fetch_json("https://xkcd.com/info.0.json")
    latest_number = latest["num"]

    # Retry because some comic numbers may not exist.
    for _ in range(20):
        number = random.randint(1, latest_number)

        try:
            return fetch_json(
                f"https://xkcd.com/{number}/info.0.json"
            )
        except urllib.error.HTTPError as error:
            if error.code != 404:
                raise

    raise RuntimeError("Could not find a valid random comic.")


def update_readme(comic: dict) -> None:
    content = README.read_text(encoding="utf-8")

    if START not in content or END not in content:
        raise RuntimeError("XKCD markers missing from README.md")

    title = comic["safe_title"]
    number = comic["num"]
    url = f"https://xkcd.com/{number}/"
    image = comic["img"]
    alt = comic["alt"]

    section = f"""\
### 🎲 Random XKCD: [{title} (#{number})]({url})

[![{title}]({image})]({url})

> {alt}

<sub>Comic by [xkcd](https://xkcd.com/), licensed under
[CC BY-NC 2.5](https://creativecommons.org/licenses/by-nc/2.5/).</sub>
"""

    before, remainder = content.split(START, 1)
    _, after = remainder.split(END, 1)

    updated = f"{before}{START}\n{section}\n{END}{after}"
    README.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    comic = get_random_comic()
    update_readme(comic)
    print(f"Updated profile with XKCD #{comic['num']}: {comic['title']}")
