import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "_ext"))

project = "Beyin Finance API"
author = "Said Uludağ"
release = "2.0.0"
copyright = "2026, Beyin Finance"

extensions = [
    "myst_parser",
    "sphinx_design",
    "sphinx_copybutton",
    "api_reference",
    "agent_files",
]

myst_enable_extensions = ["colon_fence", "deflist"]
# Headings get an address, so pages can link to [Errors](errors.md#read-an-error).
myst_heading_anchors = 4

source_suffix = {".rst": "restructuredtext", ".md": "markdown"}
templates_path = ["_templates"]
exclude_patterns = ["_build"]
nitpicky = True

html_theme = "furo"
html_title = "Beyin Finance API"
html_baseurl = os.environ.get(
    "READTHEDOCS_CANONICAL_URL", "https://docs.beyinfinance.com/en/latest/"
)
html_favicon = "_static/docs_logo_light.png"
html_static_path = ["_static"]
html_css_files = ["beyin.css"]
html_js_files = [("beyin.js", {"defer": "defer"})]
html_show_sphinx = False
html_copy_source = False
html_show_sourcelink = False
pygments_style = "github-dark"
pygments_dark_style = "github-dark"
html_theme_options = {
    "light_logo": "docs_logo_light.png",
    "dark_logo": "docs_logo.png",
    "top_of_page_buttons": [],
}

# Copy buttons copy the command only, not the output or a prompt.
copybutton_prompt_text = r"^\$ "
copybutton_prompt_is_regexp = True

# The first line is the summary in llms.txt. The rest is what an agent must know
# before it reads anything else.
agent_summary = [
    "REST API of Beyin Finance: market data, trading strategies written in plain "
    "words, backtests, signals, a strategy marketplace, and Binance Spot exit orders.",
    "- Base address: https://api.beyinfinance.com",
    "- Send `X-API-Key` and `X-API-Secret` on operations whose access is "
    '"API key or app session". Public operations need no key.',
    "- `POST` operations take JSON. `GET` operations take query parameters. "
    "`request_type` or `action` in the address selects the operation.",
    "- Permissions: `read` reads, `write` changes the account, `credits` spends credits, "
    "`trade` acts on a real Binance account.",
    "- Ask the person before any operation that spends credits or places an order. "
    "Use an idempotency key where the operation supports it.",
    "- Operations marked \"Beyin Finance app or website only\" refuse API keys.",
]
