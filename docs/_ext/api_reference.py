"""Directives for the API reference.

``operation``        one API operation: its summary, route, access, and cost
``request``          a request example, shown as cURL, Python, and JavaScript
``page-operations``  a table of the operations documented on the page
``operation-index``  every documented operation, grouped by page

The same data feeds ``operations.json`` and the Markdown files for AI agents,
which are written by the ``agent_files`` extension.
"""

import json
import re
from collections import defaultdict
from dataclasses import asdict, dataclass, field
from urllib.parse import parse_qsl

from docutils import nodes
from docutils.parsers.rst import directives
from docutils.statemachine import StringList
from sphinx.util.docutils import SphinxDirective


BASE_URL = "https://api.beyinfinance.com"

ROUTE = re.compile(
    r"^(GET|POST|PUT|PATCH|DELETE) "
    r"(/(?:user|tradingdata|ai)\?request_type=[a-z0-9_]+"
    r"|/backtest\?action=[a-z0-9_]+"
    r"|/education/v1(?:/[a-z0-9_{}-]+)+"
    r"|/)$"
)

ACCESS = {
    "key": "API key or app session",
    "guest": "No key needed",
    "guest-only": "No key. Send this request without key headers",
    "session": "Beyin Finance app or website only",
    "education-guest": "No sign-in needed",
    "education-session": "Signed-in Beyin Finance session",
    "education-leader": "Signed-in leader (instructor)",
}
PERMISSIONS = ("read", "write", "credits", "trade")
EFFECTS = {
    "read": "Reads data",
    "write": "Changes data in your account",
    "credits": "Spends credits",
    "trade": "Acts on your Binance account",
}
FIELD_HEADERS = {"Field", "Query parameter", "Path parameter"}


@dataclass
class Operation:
    method: str
    route: str
    title: str
    group: str
    reference: str
    summary: str
    access: str
    permission: str | None
    cost: str
    effect: str
    parameters: list = field(default_factory=list)
    request_example: object = None
    docname: str = ""


def describe(options, method):
    """Return the access, permission, cost, and effect text of an operation."""
    access = options["access"]
    permission = options.get("permission")
    effect = options.get("effect")
    if not effect:
        effect = EFFECTS.get(permission) or ("Reads data" if method == "GET" else "Changes data")
    return ACCESS[access], permission, options.get("cost", "Free"), effect


def shell_quote(text):
    return "'" + text.replace("'", "'\\''") + "'"


def pretty(value, indent=0, width=76):
    line = json.dumps(value, ensure_ascii=False)
    if len(line) + indent <= width or not isinstance(value, (dict, list)) or not value:
        return line
    pad = " " * (indent + 2)
    if isinstance(value, dict):
        rows = [
            f"{pad}{json.dumps(key, ensure_ascii=False)}: {pretty(item, indent + 2, width - len(key) - 4)}"
            for key, item in value.items()
        ]
        return "{\n" + ",\n".join(rows) + "\n" + " " * indent + "}"
    rows = [pad + pretty(item, indent + 2, width) for item in value]
    return "[\n" + ",\n".join(rows) + "\n" + " " * indent + "]"


def python_literal(value, indent=0, width=76):
    line = json.dumps(value, ensure_ascii=False)
    if isinstance(value, bool):
        return "True" if value else "False"
    if value is None:
        return "None"
    if not isinstance(value, (dict, list)):
        return line
    pad = " " * (indent + 4)
    if isinstance(value, dict):
        parts = [
            (json.dumps(key, ensure_ascii=False) + ": ", item) for key, item in value.items()
        ]
        opening, closing = "{", "}"
    else:
        parts = [("", item) for item in value]
        opening, closing = "[", "]"
    flat = opening + ", ".join(p + python_literal(i, 0, 10**6) for p, i in parts) + closing
    if len(flat) + indent <= width:
        return flat
    rows = [pad + p + python_literal(i, indent + 4, width) + "," for p, i in parts]
    return opening + "\n" + "\n".join(rows) + "\n" + " " * indent + closing


def request_samples(method, route, query, body, access, headers):
    """Build the same request for a terminal, Python, and JavaScript."""
    path, _, base_query = route.partition("?")
    full_query = "&".join(part for part in (base_query, query) if part)
    url = BASE_URL + path + (f"?{full_query}" if full_query else "")
    keyed = access == "key"

    curl = [f"curl {shell_quote(url)}"]
    if method not in ("GET", "POST") or (method == "POST" and body is None):
        curl.append(f"  -X {method}")
    if keyed:
        curl += ['  -H "X-API-Key: $BF_API_KEY"', '  -H "X-API-Secret: $BF_API_SECRET"']
    curl += [f"  -H {shell_quote(f'{name}: {value}')}" for name, value in headers]
    if body is not None:
        curl += ["  -H 'Content-Type: application/json'", f"  -d {shell_quote(pretty(body))}"]

    python = ["import os", "import requests", ""] if keyed else ["import requests", ""]
    python += [f"response = requests.{method.lower()}(", f'    "{BASE_URL}{path}",']
    if full_query:
        params = dict(parse_qsl(full_query))
        python.append(f"    params={python_literal(params, 4)},")
    if keyed or headers:
        python.append("    headers={")
        if keyed:
            python += [
                '        "X-API-Key": os.environ["BF_API_KEY"],',
                '        "X-API-Secret": os.environ["BF_API_SECRET"],',
            ]
        python += [f'        "{name}": "{value}",' for name, value in headers]
        python.append("    },")
    if body is not None:
        python.append(f"    json={python_literal(body, 4)},")
    python += ["    timeout=30,", ")", "response.raise_for_status()", "print(response.json())"]

    script = []
    if method == "GET" and not keyed and not headers:
        script.append("const response = await fetch(")
        script += [f'  "{url}",', ");"]
    else:
        script.append(f'const response = await fetch(\n  "{url}",\n  {{')
        script.append(f'    method: "{method}",')
        script.append("    headers: {")
        if keyed:
            script += [
                '      "X-API-Key": process.env.BF_API_KEY,',
                '      "X-API-Secret": process.env.BF_API_SECRET,',
            ]
        script += [f'      "{name}": "{value}",' for name, value in headers]
        if body is not None:
            script.append('      "Content-Type": "application/json",')
        script.append("    },")
        if body is not None:
            script.append(f"    body: JSON.stringify({pretty(body, 4)}),")
        script += ["  },", ");"]
    script += ["if (!response.ok) throw new Error(await response.text());",
               "console.log(await response.json());"]
    return {
        "cURL": ("bash", " \\\n".join(curl)),
        "Python": ("python", "\n".join(python)),
        "JavaScript": ("javascript", "\n".join(script)),
    }


def parse_headers(value):
    pairs = []
    for line in (value or "").splitlines():
        if line.strip():
            name, _, content = line.partition(":")
            pairs.append((name.strip(), content.strip()))
    return pairs


def catalog(env):
    if not hasattr(env, "bf_operations"):
        env.bf_operations = {}
    return env.bf_operations


def ordered_operations(env):
    """All operations in the order the reader meets them in the menu."""
    order, seen = [], set()

    def walk(docname):
        if docname in seen:
            return
        seen.add(docname)
        order.append(docname)
        for child in env.toctree_includes.get(docname, []):
            walk(child)

    walk(env.config.root_doc)
    return [item for docname in order for item in catalog(env).get(docname, [])]


class OperationDirective(SphinxDirective):
    required_arguments = 1
    final_argument_whitespace = True
    has_content = False
    option_spec = {
        "summary": directives.unchanged_required,
        "access": lambda value: directives.choice(value, tuple(ACCESS)),
        "permission": lambda value: directives.choice(value, PERMISSIONS),
        "cost": directives.unchanged,
        "effect": directives.unchanged,
    }

    def run(self):
        match = ROUTE.match(self.arguments[0].strip())
        if not match:
            raise self.error(f"Not a documented route: {self.arguments[0]!r}")
        for name in ("summary", "access"):
            if name not in self.options:
                raise self.error(f"The operation needs a :{name}: option")
        method, route = match.groups()
        access, permission, cost, effect = describe(self.options, method)
        operation = Operation(
            method, route, "", "", "", self.options["summary"], access, permission,
            cost, effect, docname=self.env.docname,
        )
        catalog(self.env).setdefault(self.env.docname, []).append(operation)
        self.env.temp_data["bf_operation"] = (operation, self.options["access"])

        summary = nodes.paragraph(classes=["bf-op-summary"])
        parsed, messages = self.state.inline_text(self.options["summary"], self.lineno)
        summary += parsed

        card = nodes.container(classes=["bf-op"])
        line = nodes.paragraph(classes=["bf-op__route"])
        line += nodes.inline("", method, classes=["bf-method", f"bf-method--{method.lower()}"])
        line += nodes.Text(" ")
        line += nodes.literal("", route)
        card += line
        facts = nodes.bullet_list(classes=["bf-op__facts"])
        entries = [("Access", access)]
        if permission:
            suffix = " (only when you send a key)" if self.options["access"] == "guest" else ""
            entries.append(("Permission", f"{permission}{suffix}"))
        entries += [("Cost", cost), ("Effect", effect)]
        for label, value in entries:
            paragraph = nodes.paragraph()
            paragraph += nodes.strong("", label)
            paragraph += nodes.inline("", ": ", classes=["bf-sep"])
            paragraph += nodes.Text(value)
            item = nodes.list_item("", paragraph, classes=[f"bf-fact--{label.lower()}"])
            facts += item
        card += facts
        marker = nodes.container(classes=["bf-op-marker"])
        marker["bf_operation"] = (self.env.docname, len(catalog(self.env)[self.env.docname]) - 1)
        marker += [summary, card]
        return [marker, *messages]


class RequestDirective(SphinxDirective):
    has_content = True
    option_spec = {
        "query": directives.unchanged,
        "headers": directives.unchanged,
        "title": directives.unchanged,
    }

    def run(self):
        operation, access = self.env.temp_data["bf_operation"]
        text = "\n".join(self.content).strip()
        try:
            body = json.loads(text) if text else None
            if body == {} and operation.method == "GET":
                body = None
        except ValueError as error:
            raise self.error(f"The request example is not valid JSON: {error}") from error
        if operation.request_example is None:
            operation.request_example = (
                body if body is not None else dict(parse_qsl(self.options.get("query", "")))
            )
        title = self.options.get("title", "Example request")
        lines = [f"**{title}**", ""]
        if access in ("session", "education-session", "education-leader"):
            lines += ["```json", *pretty(body).split("\n"), "```"]
        else:
            samples = request_samples(
                operation.method, operation.route, self.options.get("query", ""), body,
                access, parse_headers(self.options.get("headers")),
            )
            lines += ["::::{tab-set}", ":sync-group: language", ""]
            for label, (language, code) in samples.items():
                lines += [f":::{{tab-item}} {label}", f":sync: {label.lower()}", "",
                          f"```{language}", *code.split("\n"), "```", ":::"]
            lines.append("::::")
        holder = nodes.container(classes=["bf-request"])
        source = self.get_source_info()[0]
        self.state.nested_parse(StringList(lines, source), self.content_offset, holder)
        return [holder]


class PageOperations(nodes.General, nodes.Element):
    pass


class OperationIndex(nodes.General, nodes.Element):
    pass


class PageOperationsDirective(SphinxDirective):
    def run(self):
        return [PageOperations("")]


class OperationIndexDirective(SphinxDirective):
    def run(self):
        return [OperationIndex("")]


def purge(app, env, docname):
    catalog(env).pop(docname, None)


def merge(app, env, docnames, other):
    for docname in docnames:
        if docname in catalog(other):
            catalog(env)[docname] = catalog(other)[docname]


def cell_text(entry):
    return re.sub(r"\s+", " ", entry.astext()).strip()


def finish_operations(app, doctree):
    """Add each operation's title, link, and fields once its page is complete."""
    env = app.env
    docname = env.docname
    for table in doctree.findall(nodes.table):
        head = next(table.findall(nodes.thead), None)
        if head is None:
            continue
        labels = [cell_text(entry) for entry in head.findall(nodes.entry)]
        if labels and labels[0] in FIELD_HEADERS:
            table["classes"].append("bf-fields")
        elif len(labels) > 2:
            table["classes"].append("bf-wide")

    title = next(doctree.findall(nodes.title), None)
    group = title.astext() if title is not None else docname
    for marker in list(doctree.findall(nodes.container)):
        if "bf_operation" not in marker:
            continue
        operation = catalog(env)[docname][marker["bf_operation"][1]]
        section = marker.parent
        while section is not None and not isinstance(section, nodes.section):
            section = section.parent
        operation.title = section[0].astext()
        operation.group = group
        operation.reference = f"{docname}.html#{section['ids'][0]}"
        for table in section.findall(nodes.table):
            if "bf-fields" not in table["classes"]:
                continue
            labels = [cell_text(e) for e in next(table.findall(nodes.thead)).findall(nodes.entry)]
            place = {"Field": "body", "Query parameter": "query", "Path parameter": "path"}[labels[0]]
            for row in next(table.findall(nodes.tbody)).findall(nodes.row):
                cells = [cell_text(entry) for entry in row.children]
                if len(cells) < 4:
                    continue
                operation.parameters.append(
                    {"name": cells[0], "in": place, "type": cells[1],
                     "required": cells[2], "description": cells[3]}
                )
        marker.parent.children[marker.parent.index(marker):marker.parent.index(marker) + 1] = []
        section.insert(1, marker.children)


def link_to(app, fromdoc, operation, text):
    docname, _, anchor = operation.reference.partition(".html#")
    uri = app.builder.get_relative_uri(fromdoc, docname) + f"#{anchor}"
    return nodes.reference("", text, refuri=uri, internal=True)


def render_lists(app, doctree, docname):
    for placeholder in list(doctree.findall(PageOperations)):
        rows = catalog(app.env).get(docname, [])
        listing = nodes.bullet_list(classes=["bf-op-list"])
        for operation in rows:
            paragraph = nodes.paragraph()
            paragraph += nodes.inline(
                "", operation.method,
                classes=["bf-method", f"bf-method--{operation.method.lower()}"],
            )
            paragraph += nodes.Text(" ")
            paragraph += link_to(app, docname, operation, operation.title)
            paragraph += nodes.Text(" ")
            paragraph += nodes.inline("", plain(operation.summary), classes=["bf-op-list__text"])
            listing += nodes.list_item("", paragraph)
        placeholder.replace_self(listing)

    for placeholder in list(doctree.findall(OperationIndex)):
        grouped = defaultdict(list)
        for operation in ordered_operations(app.env):
            grouped[operation.group].append(operation)
        content = []
        for group, items in grouped.items():
            block = nodes.container(classes=["bf-index-group"])
            block += nodes.paragraph("", "", nodes.strong("", group), classes=["bf-index-title"])
            listing = nodes.bullet_list(classes=["bf-index-list"])
            for operation in items:
                paragraph = nodes.paragraph()
                paragraph += nodes.inline(
                    "", operation.method,
                    classes=["bf-method", f"bf-method--{operation.method.lower()}"],
                )
                paragraph += nodes.Text(" ")
                paragraph += link_to(app, docname, operation, operation.title)
                paragraph += nodes.Text(" ")
                paragraph += nodes.literal("", operation.route)
                paragraph += nodes.Text(" ")
                note = operation.permission or ""
                if note:
                    paragraph += nodes.inline("", note, classes=["bf-scope", f"bf-scope--{note}"])
                listing += nodes.list_item("", paragraph)
            block += listing
            content.append(block)
        placeholder.replace_self(content)


def plain(text):
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    return text.replace("`", "")


def catalog_payload(env, url_prefix):
    payload = []
    for operation in ordered_operations(env):
        item = asdict(operation)
        item.pop("docname")
        item["summary"] = plain(item["summary"])
        item["url"] = url_prefix + operation.reference
        payload.append(item)
    return payload


def setup(app):
    app.add_node(PageOperations)
    app.add_node(OperationIndex)
    app.add_directive("operation", OperationDirective)
    app.add_directive("request", RequestDirective)
    app.add_directive("page-operations", PageOperationsDirective)
    app.add_directive("operation-index", OperationIndexDirective)
    app.connect("env-purge-doc", purge)
    app.connect("env-merge-info", merge)
    app.connect("doctree-read", finish_operations)
    app.connect("doctree-resolved", render_lists)
    return {"version": "2", "parallel_read_safe": True, "parallel_write_safe": True,
            "env_version": 2}
