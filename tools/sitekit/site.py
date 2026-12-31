#!/usr/bin/env python3
"""Builds the website's front page, index.html, from index.md, the stories of the animations and START-HERE.md.

    python3 tools/sitekit/site.py            write index.html
    python3 tools/sitekit/site.py check      only say whether index.html is up to date, and whether something is missing
"""
import ast
import html
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
LANGUAGE = "Java"
GITHUB = "https://github.com/jk-boot-up/datastructures-java"
OTHERS = [('C++', 'https://jk-boot-up.github.io/datastructures-cpp/'), ('C', 'https://jk-boot-up.github.io/datastructures-c/')]
INTRO = "A data structure is a way of arranging data so that the jobs you do most often are quick."
ROW = re.compile(r"^\|(?: *\d+ *\|)? *\[([^\]]+)\]\(([a-z-]+/[a-z0-9-]+)/README\.md\) *\| *([^|]*?) *\|", re.M)
NAME = re.compile(r"^(.*?)(?: v\d)?(?: \(([^)]*)\))?$")
NEW_TAB = ' target="_blank" rel="noopener"'


def course():
    """The categories of index.md: title and projects, each with its path, name, form and worked example."""
    result = []
    for part in re.split(r"^## ", (ROOT / "index.md").read_text(), flags=re.M)[1:]:
        rows = []
        for name, path, example in ROW.findall(part):
            structure, form = NAME.match(name).groups()
            rows.append({"path": path, "name": structure, "form": form or "", "example": example})
        if rows:
            result.append((part.partition("\n")[0].strip(), rows))
    return result


def base(path):
    """The projects that are forms of one structure belong together: 01-static-array-v1, -v2 and so on."""
    return re.sub(r"-v\d$", "", path)


def idea(path):
    """The one sentence that the story of a structure begins with."""
    story = ROOT / "tools/animkit/stories" / (base(path).split("/")[1][3:].replace("-", "_") + ".py")
    for part in ast.parse(story.read_text()).body:
        if isinstance(part, ast.Assign) and part.targets[0].id == "SUBTITLE":
            return ast.literal_eval(part.value)
    raise SystemExit("no SUBTITLE in %s" % story)


def anchor(title):
    return re.sub(r"[^a-z]+", "-", title.lower()).strip("-")


def learn():
    """What START-HERE.md explains, for a visitor to whom data structures are new."""
    page = ROOT / "START-HERE.md"
    if not page.exists():
        return "<p>%s Begin with the static array: every other structure is compared with it.</p>" % html.escape(INTRO)
    ideas = re.findall(r"^## \d+\. (.+)$", page.read_text(), re.M)
    return '<p>%s</p><ul>%s</ul><p><a href="START-HERE.html"%s>Start here</a></p>' % (
        html.escape(INTRO), "".join("<li>%s</li>" % html.escape(i) for i in ideas), NEW_TAB)


def build():
    e = html.escape
    categories = course()
    cards, chips, watch, count = [], [], 0, 0
    for title, rows in categories:
        chips.append('<a href="#%s">%s</a>' % (anchor(title), e(title)))
        cards.append('<section class="cat" id="%s"><h2>%s</h2><div class="cards">' % (anchor(title), e(title)))
        groups = {}
        for row in rows:
            groups.setdefault(base(row["path"]), []).append(row)
        for forms in groups.values():
            count += 1
            lines = []
            for row in forms:
                page = row["path"] + "/docs/animation.html"
                label = row["name"] + (", " + row["form"].lower() if row["form"] else "")
                go = ""
                if (ROOT / page).exists():
                    watch += 1
                    go = '<a class="go" href="%s" aria-label="Watch %s"%s>▶ Watch</a>' % (page, e(label), NEW_TAB)
                lines.append('<li><span>%s</span>%s<a href="%s/tree/main/%s" aria-label="Code of %s"%s>Code</a></li>' % (
                    e(row["form"]), go, GITHUB, row["path"], e(label), NEW_TAB))
            cards.append('<article class="card"><h3>%s</h3><p>%s</p><p class="scene">%s</p><ul class="forms">%s</ul></article>' % (
                e(forms[0]["name"]), e(idea(forms[0]["path"])), e(forms[0]["example"]), "".join(lines)))
        cards.append("</div></section>")
    others = " and ".join('<a href="%s">%s</a>' % (url, e(name)) for name, url in OTHERS)
    values = {"__COUNT__": str(count), "__WATCH__": str(watch), "__GITHUB__": GITHUB, "__CHIPS__": "".join(chips), "__LEARN__": learn(),
              "__LANGUAGE__": LANGUAGE, "__OTHERS__": others, "__CARDS__": "\n".join(cards)}
    page = (pathlib.Path(__file__).parent / "template.html").read_text()
    for key, value in values.items():
        page = page.replace(key, value)
    return page, {r["path"] for _, rows in categories for r in rows}, count


def main():
    page, listed, count = build()
    there = {str(p.parent.relative_to(ROOT)) for p in ROOT.glob("*/[0-9][0-9]-*/README.md")}
    problems = ["not in index.md: " + p for p in sorted(there - listed)]
    problems += ["in index.md, but there is no such project: " + p for p in sorted(listed - there)]
    problems += ["no animation: " + p for p in sorted(listed) if not (ROOT / p / "docs/animation.html").exists()]
    problems += ["a link of the front page leads nowhere: " + h for h in sorted(set(re.findall(r'href="([^"#:]+)"', page))) if not (ROOT / h).exists()]
    out = ROOT / "index.html"
    if sys.argv[1:] == ["check"]:
        if not out.exists() or out.read_text() != page:
            problems.append("index.html is old: run python3 tools/sitekit/site.py")
    else:
        out.write_text(page)
    print("\n".join(problems) or "%d structures, %d projects, all listed" % (count, len(listed)))
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
