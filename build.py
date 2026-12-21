"""Build the static nbsystems.dev pages from the Markdown sources in src/.

Run: uv run --with markdown python build.py
Output goes to docs/ (Cloudflare Workers Static Assets).
"""
import html
import pathlib
from html.parser import HTMLParser

import markdown

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "docs"
ORIGIN = "https://nbsystems.dev"

PAGES = {
    "privacy": (["src/privacy.md"], "nbOS Launcher Privacy Policy"),
    "licenses": (["src/licenses.md", "src/third-party.md", "src/third-party-mit.md"], "nbOS licenses"),
    "nerdbase-backup": (["src/nerdbase-backup.md"], "nerdbase-backup"),
    "nerdbase-backup-privacy": (["src/nerdbase-backup-privacy.md"], "nerdbase-backup Privacy Policy"),
}

# Repository-relative links in the copied notices point into the (private) source repository; on the site they
# refer to sections of the same page.
LINK_REWRITES = {
    "[`LICENSES/THIRD_PARTY_MIT.md`](LICENSES/THIRD_PARTY_MIT.md)": "the Third-party MIT licenses section below",
    "[`ASSET_LICENSES.md`](ASSET_LICENSES.md)": "the Visual asset licenses section above",
    "[`THIRD_PARTY.md`](../THIRD_PARTY.md)": "the Third-party components section above",
    "[`LICENSE`](../LICENSE)": "the nbOS MIT license",
}

STYLE = """
:root { color-scheme: dark light; --bg:#11121b; --fg:#e4e4ee; --muted:#9698aa; --accent:#be96ff; --line:#2c2e40; }
@media (prefers-color-scheme: light) { :root { --bg:#f6f6fa; --fg:#1b1c26; --muted:#5a5c6e; --accent:#6a3fc8; --line:#d9d9e4; } }
* { box-sizing: border-box; }
body { margin:0; background:var(--bg); color:var(--fg); font:16px/1.6 ui-monospace,"JetBrains Mono","Noto Sans Mono",monospace; }
main { max-width: 46rem; margin: 0 auto; padding: 2.5rem 1.25rem 4rem; }
header { display:flex; justify-content:space-between; align-items:baseline; flex-wrap:wrap; gap:.5rem; border-bottom: 1px solid var(--line); margin-bottom: 2rem; padding-bottom: .75rem; }
header a { color: var(--accent); text-decoration: none; font-weight: 700; }
nav a { color: var(--muted); margin-left: 1rem; font-size: .9rem; }
h1 { font-size: 1.6rem; line-height: 1.25; } h2 { font-size: 1.2rem; margin-top: 2.2rem; } h3 { font-size: 1.05rem; }
a { color: var(--accent); } code { font-size: .92em; color: var(--muted); }
blockquote { margin: 1rem 0; padding-left: 1rem; border-left: 3px solid var(--line); color: var(--muted); }
li { margin: .35rem 0; } footer { margin-top: 3rem; color: var(--muted); font-size: .85rem; }
"""


def page(slug: str, title: str, body: str) -> str:
    up = "../"
    drive = slug.startswith("nerdbase-backup")
    navigation = (f'<a href="{up}nerdbase-backup/">About</a><a href="{up}nerdbase-backup-privacy/">Privacy</a>'
                  if drive else f'<a href="{up}privacy/">Privacy</a><a href="{up}licenses/">Licenses</a>')
    contact = ('Maintainer: <a href="https://github.com/nerdislb">nerdislb</a> · '
               '<a href="https://github.com/nerdislb/nbsystems.dev/issues">General questions</a>'
               if drive else 'Contact: <a href="mailto:support@nbsystems.dev">support@nbsystems.dev</a> ·\n'
               'privacy: <a href="mailto:privacy@nbsystems.dev">privacy@nbsystems.dev</a> ·\n'
               'security: <a href="mailto:security@nbsystems.dev">security@nbsystems.dev</a>')
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<link rel="canonical" href="{ORIGIN}/{slug}/">
<style>{STYLE}</style>
</head>
<body>
<main>
<header><a href="{up or './'}">nbsystems.dev</a><nav>{navigation}</nav></header>
{body}
<footer>{contact}</footer>
</main>
</body>
</html>
"""


class SearchMetadata(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.canonicals = []
        self.noindex = False

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "link" and values.get("rel") == "canonical":
            self.canonicals.append(values.get("href"))
        if tag == "meta" and values.get("name") in ("robots", "googlebot"):
            if "noindex" in values.get("content", "").lower():
                self.noindex = True


def write_sitemap() -> None:
    urls = []
    for path in sorted(OUT.rglob("*.html")):
        meta = SearchMetadata()
        meta.feed(path.read_text().split("</head>", 1)[0])
        if meta.noindex:
            continue
        relative = path.relative_to(OUT).as_posix()
        route = relative.removesuffix("index.html") if path.name == "index.html" else relative.removesuffix(".html")
        url = f"{ORIGIN}/{route}"
        if meta.canonicals != [url]:
            raise ValueError(f"{path}: expected exactly one canonical pointing to {url}")
        urls.append(f"  <url><loc>{html.escape(url)}</loc></url>")
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls) + "\n</urlset>\n"
    )


def main() -> None:
    OUT.mkdir(exist_ok=True)
    (OUT / ".nojekyll").write_text("")
    # docs/index.html is maintained directly as the main nbsystems.dev site.
    for slug, (sources, title) in PAGES.items():
        text = "\n\n".join((ROOT / src).read_text() for src in sources)
        for old, new in LINK_REWRITES.items():
            text = text.replace(old, new)
        body = markdown.markdown(text, extensions=["sane_lists"])
        (OUT / slug).mkdir(exist_ok=True)
        (OUT / slug / "index.html").write_text(page(slug, title, body))
        print("built", slug)
    write_sitemap()


if __name__ == "__main__":
    main()
