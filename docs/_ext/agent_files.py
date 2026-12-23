"""Write plain Markdown copies of the documentation for AI agents.

The build output gets one ``.md`` file next to every page, ``llms.txt`` (an
index), ``llms-full.txt`` (every page in one file), and ``operations.json``
(every operation with its fields and an example). Read the Docs serves the two
``llms`` files from the root of the documentation domain.
"""

import json
import re
from pathlib import Path

from api_reference import (
    ACCESS, catalog_payload, describe, ordered_operations, parse_headers, plain, request_samples,
)

_OPTION = re.compile(r"^:([a-z-]+):\s?(.*)$")
_PAGES_WITH_OLD_ADDRESSES = {
    "endpoints", "education", "quickstart", "strategy-backtest", "troubleshooting",
}
_ADMONITIONS = {"note": "Note", "tip": "Tip", "warning": "Warning", "important": "Important",
                "danger": "Danger"}


def _split_options(lines):
    options, index = {}, 0
    while index < len(lines):
        match = _OPTION.match(lines[index])
        if match:
            name = match[1]
            options[name] = match[2]
        elif lines[index].startswith("  ") and options:
            options[name] += "\n" + lines[index].strip()
        else:
            break
        index += 1
    while index < len(lines) and not lines[index].strip():
        index += 1
    return options, lines[index:]


class Converter:
    """Turn the directives used in these pages into ordinary Markdown."""

    def __init__(self, env, docname, base_url):
        self.env, self.docname, self.base_url = env, docname, base_url
        self.operation = None

    def convert(self, source):
        source = source.replace("\r\n", "\n")
        if source.startswith("---\n"):
            source = source.split("\n---\n", 1)[1]
        text = "\n".join(self._blocks(source.split("\n")))
        text = re.sub(r"\{(?:term|doc|ref)\}`([^`<]+?)(?:\s*<[^>]+>)?`", r"\1", text)
        text = re.sub(r"\]\(([^)\s]+)\)", self._link, text)
        return re.sub(r"\n{3,}", "\n\n", text).strip() + "\n"

    def _link(self, match):
        target = match[1]
        if re.match(r"^(https?:|mailto:)", target):
            return match[0]
        path, _, anchor = target.partition("#")
        page = self.docname
        if path:
            base = self.docname.split("/")[:-1]
            for part in path.split("/"):
                if part == "..":
                    base.pop()
                elif part != ".":
                    base.append(part)
            page = re.sub(r"\.rst$", ".md", "/".join(base))
        else:
            page += ".md"
        return f"]({self.base_url}{page}{'#' + anchor if anchor else ''})"

    def _blocks(self, lines):
        out, index = [], 0
        while index < len(lines):
            line = lines[index]
            opening = re.match(r"^(`{3,}|:{3,})(?:\{([a-z-]+)\})?\s*(.*)$", line)
            if not opening:
                out.append(line)
                index += 1
                continue
            fence, name, argument = opening.groups()
            end = index + 1
            while end < len(lines) and lines[end].rstrip() != fence:
                end += 1
            body = lines[index + 1:end]
            if name is None:
                out += lines[index:end + 1]
            else:
                out += self._directive(name, argument.strip(), body)
            index = end + 1
        return out

    def _directive(self, name, argument, body):
        options, content = _split_options(body)
        if name == "operation":
            method, route = argument.split(" ", 1)
            self.operation = (method, route, options["access"])
            access, permission, cost, effect = describe(options, method)
            rows = [options["summary"], "", f"`{method} {route}`", "", f"- Access: {access}"]
            if permission:
                suffix = " (only when you send a key)" if options["access"] == "guest" else ""
                rows.append(f"- Permission: `{permission}`{suffix}")
            return rows + [f"- Cost: {cost}", f"- Effect: {effect}"]
        if name == "request":
            method, route, access = self.operation
            text = "\n".join(content).strip()
            data = json.loads(text) if text else None
            title = options.get("title", "Example request")
            if access in ("session", "education-session", "education-leader"):
                return [f"**{title}**", "", "```json", text, "```"]
            language, code = request_samples(
                method, route, options.get("query", ""), data, access,
                parse_headers(options.get("headers")),
            )["cURL"]
            return [f"**{title}**", "", f"```{language}", *code.split("\n"), "```"]
        if name == "page-operations":
            return [
                f"- [{item.title}](#{item.reference.partition('#')[2]}): {plain(item.summary)}"
                for item in ordered_operations(self.env) if item.docname == self.docname
            ]
        if name in _ADMONITIONS or name == "admonition":
            title = argument if name == "admonition" else _ADMONITIONS[name]
            inner = self._blocks(content)
            while inner and not inner[-1].strip():
                inner.pop()
            inner[0] = f"**{title}:** {inner[0]}"
            return [f"> {row}".rstrip() for row in inner]
        if name == "dropdown":
            return [f"**{argument}**", "", *self._blocks(content)]
        if name == "glossary":
            rows, term = [], None
            for row in content:
                if row and not row.startswith(" "):
                    term = row.strip()
                elif row.strip():
                    if term:
                        rows.append(f"- **{term}:** {row.strip()}")
                        term = None
                    else:
                        rows[-1] += " " + row.strip()
            return rows
        if name in ("tab-set", "grid", "container"):
            return self._blocks(content)
        if name == "tab-item":
            return [f"**{argument}**", "", *self._blocks(content)]
        if name == "toctree":
            return []
        raise ValueError(f"{self.docname}: no Markdown form for the {name!r} directive")


def reading_order(env):
    """Pages with the menu heading they are listed under."""
    from sphinx import addnodes

    pages, seen = [], {env.config.root_doc}

    def add(caption, docname):
        if docname in seen:
            return
        seen.add(docname)
        pages.append((caption, docname))
        for child in env.toctree_includes.get(docname, []):
            add(caption, child)

    for tree in env.get_doctree(env.config.root_doc).findall(addnodes.toctree):
        for _title, docname in tree["entries"]:
            if docname in env.found_docs:
                add(tree["caption"] or "Documentation", docname)
    return pages


def write_files(app, exception):
    if exception is not None or app.builder.format != "html":
        return
    env, out = app.env, Path(app.outdir)
    base_url = app.config.html_baseurl.rstrip("/") + "/"
    pages = reading_order(env)

    payload = catalog_payload(env, base_url)
    (out / "operations.json").write_text(
        json.dumps({"base_url": "https://api.beyinfinance.com", "documentation": base_url,
                    "operations": payload}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    converted = {}
    for _caption, docname in pages:
        path = Path(env.doc2path(docname))
        if path.suffix == ".md":
            converted[docname] = Converter(env, docname, base_url).convert(
                path.read_text(encoding="utf-8"))
        elif docname == "operations":
            rows = ["# All operations", "",
                    f"The same list with fields and examples: [operations.json]({base_url}operations.json)"]
            group = None
            for item in payload:
                if item["group"] != group:
                    group = item["group"]
                    rows += ["", f"## {group}", ""]
                scope = f" (permission: {item['permission']})" if item["permission"] else ""
                link = item["url"].replace(".html#", ".md#")
                rows.append(f"- `{item['method']} {item['route']}`: [{item['title']}]({link})."
                            f" {item['summary']}{scope}")
            converted[docname] = "\n".join(rows) + "\n"

    summary = app.config.agent_summary
    index = [f"# {app.config.project}", "", f"> {summary[0]}", "", *summary[1:], ""]
    caption = None
    for heading, docname in pages:
        if docname not in converted:
            continue
        if heading != caption:
            caption = heading
            index += ["", f"## {heading}", ""]
        title = env.titles[docname].astext()
        meta = env.metadata.get(docname, {}).get("description", "")
        index.append(f"- [{title}]({base_url}{docname}.md)" + (f": {meta}" if meta else ""))
    index += ["", "## Machine-readable files", "",
              f"- [Every page in one file]({base_url}llms-full.txt)",
              f"- [Every operation as JSON]({base_url}operations.json): method, route, access, "
              "permission, cost, effect, fields, and a request example"]
    index_text = re.sub(r"\n{3,}", "\n\n", "\n".join(index)).strip() + "\n"
    (out / "llms.txt").write_text(index_text, encoding="utf-8")
    (out / "index.md").write_text(index_text, encoding="utf-8")

    for docname, text in converted.items():
        target = out / f"{docname}.md"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    full = [index_text] + [
        f"<!-- {base_url}{docname}.html -->\n\n{converted[docname]}"
        for _caption, docname in pages if docname in converted
    ]
    (out / "llms-full.txt").write_text("\n---\n\n".join(full), encoding="utf-8")


def page_context(app, pagename, templatename, context, doctree):
    if doctree is not None:
        context["markdown_url"] = context["pathto"](f"{pagename}.md", 1)
        meta = app.env.metadata.get(pagename, {})
        context["page_description"] = meta.get("description", "")
        context["page_section"] = dict(
            (docname, caption) for caption, docname in reading_order(app.env)
        ).get(pagename, "")
        if pagename in _PAGES_WITH_OLD_ADDRESSES:
            app.add_js_file("legacy-anchors.js")


def setup(app):
    app.add_config_value("agent_summary", [], "html")
    app.connect("html-page-context", page_context)
    app.connect("build-finished", write_files)
    return {"version": "1", "parallel_read_safe": True, "parallel_write_safe": True}
