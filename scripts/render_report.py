"""Render a portable Chinese tennis review from a JSON report."""

import argparse
import json
from html import escape
from pathlib import Path, PurePosixPath
from string import Template
from urllib.parse import quote


TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "report.html"


def text(value):
    return escape(value, quote=True)


def media_path(value):
    path = PurePosixPath(value)
    if (
        path.is_absolute() or ".." in path.parts or not path.parts
        or "\\" in value or ":" in path.parts[0]
    ):
        raise ValueError(f"Use a relative media path under the report directory: {value}")
    return quote(path.as_posix(), safe="/")


def media_list(items):
    figures = []
    for item in items:
        path = media_path(item["path"])
        caption = text(item["caption"])
        if item["kind"] == "video":
            element = (
                f'<video controls playsinline preload="metadata" aria-label="{caption}" src="{path}">'
                f'<a href="{path}">打开短片</a></video>'
            )
        elif item["kind"] == "image":
            element = f'<img src="{path}" alt="{text(item["alt"])}" loading="lazy">'
        else:
            raise ValueError(f'Invalid media kind: {item["kind"]}')
        figures.append(f"<figure>{element}<figcaption>{caption}</figcaption></figure>")
    return f'<div class="media">{"".join(figures)}</div>' if figures else ""


def render_story(story):
    labels = (("observation", "画面"), ("interpretation", "训练假设"), ("unknown", "看不清"))
    claims = "".join(
        f"<div><dt>{label}</dt><dd>{text(story[key])}</dd></div>"
        for key, label in labels
        if story.get(key)
    )
    source = text(story["source"])
    return (
        f'<article class="story"><div><h3>{text(story["title"])}</h3>'
        f'<p class="source">{source}</p><dl class="claims">{claims}</dl></div>'
        f'{media_list(story.get("media", []))}</article>'
    )


def render_drill(drill):
    return (
        f'<article><h3>{text(drill["title"])}</h3><p>{text(drill["action"])}</p>'
        f'<p><strong>复测</strong>　{text(drill["check"])}</p></article>'
    )


def render(data):
    if not 1 <= len(data["drills"]) <= 2:
        raise ValueError("A report needs one or two drills.")
    highlight_items = data.get("highlights", [])
    if len(highlight_items) > 2:
        raise ValueError("A report supports up to two highlight clips.")

    sections = {}
    sections["stories"] = "".join(render_story(item) for item in data["stories"])
    sections["drills"] = "".join(render_drill(item) for item in data["drills"])
    sections["sources"] = "".join(f"<li>{text(item)}</li>" for item in data["sources"])
    sections["highlight_nav"] = '<a href="#highlights">球场高光</a>' if highlight_items else ""
    sections["highlights"] = ""
    if highlight_items:
        highlights = "".join(media_list([item]) for item in highlight_items)
        sections["highlights"] = (
            '<section id="highlights" class="section"><h2>球场高光</h2>'
            f'<div class="highlights">{highlights}</div></section>'
        )

    fields = ("title", "edition", "verdict", "setup", "coverage", "footer")
    return Template(TEMPLATE.read_text(encoding="utf-8")).substitute(
        **{field: text(data[field]) for field in fields}, **sections
    )

def validate_media(data, directory):
    items = [item for story in data["stories"] for item in story.get("media", [])]
    items.extend(data.get("highlights", []))
    directory = directory.resolve()
    for item in items:
        value = item["path"]
        media_path(value)
        media = (directory / value).resolve()
        if not media.is_relative_to(directory) or not media.is_file():
            raise ValueError(f"Media missing from the report directory: {value}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Report JSON")
    parser.add_argument("output", type=Path, help="Destination HTML")
    args = parser.parse_args()
    try:
        report = json.loads(args.input.read_text(encoding="utf-8"))
        page = render(report)
        validate_media(report, args.output.parent)
        args.output.write_text(page, encoding="utf-8")
    except (OSError, KeyError, TypeError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
