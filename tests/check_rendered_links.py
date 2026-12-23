"""Check the built site: links, old addresses, and the files for AI agents."""

import json
import posixpath
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


class DocumentParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.links = []
        self.duplicate_ids = set()

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        element_id = values.get("id")
        if element_id:
            if element_id in self.ids:
                self.duplicate_ids.add(element_id)
            self.ids.add(element_id)
        if tag == "a" and values.get("href"):
            self.links.append(values["href"])


def parse_document(path):
    parser = DocumentParser()
    parser.feed(path.read_text(encoding="utf-8"))
    return parser


def main():
    build_dir = Path(sys.argv[1] if len(sys.argv) > 1 else "_build/html")
    failures = []
    documents = {
        path.relative_to(build_dir).as_posix(): parse_document(path)
        for path in build_dir.rglob("*.html")
        if "_static" not in path.parts
    }

    def check(source, href):
        target = urlsplit(href)
        if target.scheme or target.netloc:
            return
        name = source
        if target.path:
            name = posixpath.normpath(
                posixpath.join(posixpath.dirname(source), unquote(target.path))
            )
        if not name.endswith(".html"):
            if not (build_dir / name).exists():
                failures.append(f"{source}: missing file {href}")
            return
        document = documents.get(name)
        if document is None:
            failures.append(f"{source}: missing document {href}")
            return
        fragment = unquote(target.fragment)
        if fragment and fragment not in document.ids:
            failures.append(f"{source}: missing anchor {href}")

    for name, document in documents.items():
        if document.duplicate_ids:
            failures.append(f"{name}: duplicate anchors {sorted(document.duplicate_ids)}")
        for href in document.links:
            check(name, href)

    # Addresses from the time when the reference was one page.
    script = (build_dir / "_static" / "legacy-anchors.js").read_text(encoding="utf-8")
    legacy = json.loads(script[script.index("{"):script.rindex("}") + 1])
    for page, anchors in legacy.items():
        for target in anchors.values():
            check(f"{page}.html", target)

    catalog = json.loads((build_dir / "operations.json").read_text(encoding="utf-8"))
    operations = catalog["operations"]
    routes = {(operation["method"], operation["route"]) for operation in operations}
    if len(routes) != len(operations):
        failures.append("operations.json: duplicate operation")
    index = documents.get("operations.html")
    if not index:
        failures.append("operations.html: missing operation index")
    for operation in operations:
        if index and operation["reference"] not in index.links:
            failures.append(f"operations.html: no link to {operation['route']}")
        check("index.html", operation["reference"])
    for example in (
        ("GET", "/tradingdata?request_type=market_quote"),
        ("POST", "/ai?request_type=ai_chat_history"),
        ("POST", "/backtest?action=cancel"),
        ("POST", "/user?request_type=marketplace_publish"),
        ("POST", "/education/v1/checkouts"),
    ):
        if example not in routes:
            failures.append(f"operations.json: missing {example}")

    # Markdown copies must not contain directives that only the site understands.
    markdown = [build_dir / "llms.txt", build_dir / "llms-full.txt",
                *(path for path in build_dir.rglob("*.md"))]
    base = catalog["documentation"]
    for path in markdown:
        text = path.read_text(encoding="utf-8")
        if re.search(r"^(?:`{3,}|:{3,})\{|\{(?:term|doc|ref)\}`", text, re.M):
            failures.append(f"{path.name}: directive left in the Markdown copy")
        for target in re.findall(rf"\]\({re.escape(base)}([^)\s]+)\)", text):
            page, _, anchor = target.partition("#")
            if not (build_dir / page).exists():
                failures.append(f"{path.name}: missing file {target}")
            elif anchor and page.endswith(".md"):
                document = documents.get(page[:-3] + ".html")
                if document is None or anchor not in document.ids:
                    failures.append(f"{path.name}: missing anchor {target}")
    full = (build_dir / "llms-full.txt").read_text(encoding="utf-8")
    for method, route in routes:
        if f"`{method} {route}`" not in full:
            failures.append(f"llms-full.txt: missing {method} {route}")

    if failures:
        raise SystemExit("\n".join(failures))

    count = sum(len(anchors) for anchors in legacy.values())
    print(f"Validated {len(documents)} pages, {count} old addresses, "
          f"{len(operations)} operations, and {len(markdown)} Markdown files.")


if __name__ == "__main__":
    main()
