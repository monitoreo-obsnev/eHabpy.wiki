"""Write _Sidebar.md: every page of the wiki with all its sections (## and ###), folded.

Run it from the wiki after adding, renaming or removing a section or a page:

    python scripts/sidebar.py

The order of the pages is the one of SIDEBAR below; each page shows its sections in a <details> that opens with its
arrow, with links to their anchors as GitHub makes them.
"""
import re
import unicodedata
from pathlib import Path

WIKI = Path(__file__).resolve().parent.parent

# (page, title in the sidebar), in the order of the sidebar
SIDEBAR = [
    ("Desktop-app", "Desktop app"),
    ("Installation", "Installation"),
    ("Running", "Running"),
    ("HFT-tutorial", "HFT tutorial"),
    ("Similarity-and-landscape-metrics", "Similarity and landscape metrics"),
    ("Interpreting-the-outputs", "Interpreting the outputs"),
    ("How-the-HFT-model-works", "How the HFT model works"),
]

HEAD = "**[eHabitat+](Home)**"
FOOT = "[Repository](https://github.com/monitoreo-obsnev/eHabpy) · [DOI](https://doi.org/10.5281/zenodo.595844)"


def plain(text, code=False):
    """The text of a heading as GitHub shows it: without links, tags and emphasis; code as it is.

    With code=True the code keeps its backticks (for the title in the sidebar, where <id> would be a tag)."""
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    out = []
    for part in re.split(r"(`[^`]*`)", text):
        if part.startswith("`"):
            out.append(part if code else part[1:-1])
        else:
            part = re.sub(r"<[^>]+>", "", part).replace("*", "")
            out.append(re.sub(r"(?<!\w)_+|_+(?!\w)", "", part))  # _emphasis_, not the _ inside a name
    return "".join(out).strip()


def slug(text):
    """The anchor GitHub gives a heading: lower case, letters, digits, '-' and '_', spaces as '-'."""
    out = []
    for ch in text.lower():
        if ch in " -":
            out.append("-")
        elif ch == "_" or unicodedata.category(ch)[0] in "LN":
            out.append(ch)
    return "".join(out)


def sections(page):
    """The (level, text, anchor) of the ## and ### headings of a page, outside code blocks."""
    out, seen, fence = [], {}, False
    for line in (WIKI / f"{page}.md").read_text(encoding="utf-8").splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            fence = not fence
            continue
        m = None if fence else re.match(r"(#{1,6})\s+(.*?)\s*#*\s*$", line)
        if not m:
            continue
        text = plain(m.group(2), code=True)
        base = slug(plain(m.group(2)))
        n = seen.get(base, 0)
        seen[base] = n + 1
        anchor = base if n == 0 else f"{base}-{n}"
        if len(m.group(1)) in (2, 3):
            out.append((len(m.group(1)), text, anchor))
    return out


def page_block(page, title):
    if page.startswith("http"):
        return f"- [{title}]({page})"
    secs = sections(page)
    if not secs:
        return f"- [{title}]({page})"
    lines = [f'<details><summary><a href="{page}">{title}</a></summary>', ""]
    for level, text, anchor in secs:
        indent = "  " if level == 3 else ""
        lines.append(f"{indent}- [{text}]({page}#{anchor})")
    lines += ["", "</details>"]
    return "\n".join(lines)


def main():
    text = "\n\n".join([HEAD, *(page_block(page, title) for page, title in SIDEBAR), FOOT]) + "\n"
    (WIKI / "_Sidebar.md").write_text(text, encoding="utf-8")
    print(f"_Sidebar.md: {text.count('](')} links")


if __name__ == "__main__":
    main()
