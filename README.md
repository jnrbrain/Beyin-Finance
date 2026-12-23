# Beyin Finance API Documentation

Public API documentation for [Beyin Finance](https://beyinfinance.com),
published at [docs.beyinfinance.com](https://docs.beyinfinance.com).

New to the API? Start with [Key ideas](docs/concepts.md) and the
[Quickstart](docs/quickstart.md).

## Where things are

| Path | Content |
|------|---------|
| `docs/concepts.md`, `docs/quickstart.md`, `docs/authentication.md`, `docs/requests.md`, `docs/errors.md`, `docs/plans-and-credits.md`, `docs/ai-agents.md` | Start pages |
| `docs/strategy-backtest.md`, `docs/backtest-model.md`, `docs/troubleshooting.md` | Guides |
| `docs/reference/` | One page for each group of operations |
| `docs/education*.md` | The Education API. It needs an app session, not a key. |
| `docs/endpoints.md` | Overview of the reference. Old links such as `endpoints.html#get-result` start here and move on to the new page. |
| `docs/_static/legacy-anchors.js` | The list of old and new addresses |
| `docs/_ext/` | The directives below, and the files for AI agents |

## Write an operation

Each operation starts with a card. The build uses it for the page, the list of all
operations, and `operations.json`:

````markdown
## Get account info

```{operation} POST /user?request_type=account_info
:access: key
:permission: read
:summary: Returns your plan, credits, connections, settings, and strategies.
```
````

- `access`: `key`, `guest`, `guest-only`, or `session`. The Education API uses
  `education-guest`, `education-session`, or `education-leader`.
- `permission`: `read`, `write`, `credits`, or `trade`, as in the server code.
- `cost` and `effect` are optional. Set them when the default does not fit.

A `{request}` block with JSON creates the examples for cURL, Python, and JavaScript.
Use `:query:` for query parameters and `:headers:` for extra headers.

Write short sentences and explain what a field means to the reader. Leave out details
of the server. Document an operation only after it is live.

## Build

```bash
python -m pip install -r docs/requirements.txt
python -m unittest discover -s tests
python -m sphinx -E -W --keep-going -b html docs _build/html
python tests/check_rendered_links.py _build/html
```

The build also writes `llms.txt`, `llms-full.txt`, `operations.json`, and a Markdown
copy of every page.
