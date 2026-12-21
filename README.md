# nbsystems.dev

Business homepage, app downloads, support and privacy pages for nbsystems.dev. The production domain serves `docs/` through Cloudflare Workers Static Assets on pushes to `main`. Cloudflare redirects HTTP requests for nbsystems.dev to HTTPS, preserving paths and queries.

- Sources: `src/privacy.md` (copy of `PRIVACY.md` from the nbOS repository) and `src/licenses.md`, `src/third-party.md`, `src/third-party-mit.md`
  (`ASSET_LICENSES.md`, `THIRD_PARTY.md`, `LICENSES/THIRD_PARTY_MIT.md`).
- Maintain the homepage and app pages directly in `docs/`. Give public pages a self-referencing HTTPS canonical using the final extensionless URL. Keep `noindex` on pages that should stay out of search.
- Build: `uv run --with markdown python build.py` regenerates the Markdown pages and `docs/sitemap.xml`, excluding `noindex` pages. Commit the generated output too.
- Update the policy in the nbOS repository first, copy it to `src/`, rebuild and commit both.
