# Handoff — Continuing on Another Machine

Everything needed to pick the project up from a fresh clone. Read [decisions.md](decisions.md) first for the "what" and "why".

## Where things stand (2026-10-26)

- **Phase 1 (static mockup)** is done and keeps being refined on `main`. Published at https://guiooak.github.io/guicarvalho-portal/ (redeployed on every push that touches `mockup/`).
- **Phase 2 (Rails app)** has not started. No `rails new` yet.
- Latest work: Vida/Tech blog groups, newsletter group choice, the back-cover footer, the newsletter note as a falling modal, the admin "Grupos do blog" panel.

## Setup

```bash
git clone git@github.com:guiooak/guicarvalho-portal.git
cd guicarvalho-portal
python3 tools/mockup/serve.py
```

Then open http://localhost:8000/ (the page directory) or http://localhost:8000/br/index.html.

- Python 3.12+ is the only requirement for the mockup (standard library only). The server sends no-cache headers.
- `gh` (GitHub CLI) is handy for watching the Pages deploy: `gh run list --workflow mockup-pages.yml`.
- For phase 2 the machine needs Ruby 3.4 and Rails 8 (see [plans/architecture.md](plans/architecture.md), "Local environment").

## Changing the mockup

| What | Where |
|---|---|
| Page content and structure | `tools/mockup/gen/*.py`, then regenerate |
| Styles | `mockup/assets/stylesheets/` (hand-written, one file per component) |
| Header, footer, newsletter modal, SVG sprite, theme and notes switches | `mockup/assets/javascripts/mockup.js` (hand-written) |
| Style guide, page directory | `mockup/styleguide/index.html`, `mockup/index.html` (hand-written) |

Regenerate every page:

```bash
cd tools/mockup/gen && for f in bento revista timeline caderno indice pages pages_en pages_m4 emails admin; do python3 $f.py; done && python3 post_links.py
```

Details, file map and dry runs (`MOCKUP_OUT`) in [../tools/mockup/README.md](../tools/mockup/README.md). Exploration pages have their own scripts (`blog_groups_explore.py`, `newsletter_choice_explore.py`, `footer_explore.py`).

Things to keep in mind:

- **The pt site is the reference.** Any change made in Portuguese must be mirrored in `pages_en.py` / `en_data.py`, translating only.
- When `mockup.js` or a stylesheet changes in a way browsers might cache, bump the `?v=` in the asset URLs (search for `?v=2026-10-23` in `tools/` and `mockup/`).
- Run `python3 tools/mockup/validate.py mockup/**/*.html` for a quick markup check, and look at pages at 375 px and 1280 px wide (no horizontal scroll).
- `post_links.py` must run last; it points every post link at the one sample post per locale.

## Publishing

Push to `main`. The workflow in `.github/workflows/mockup-pages.yml` uploads `mockup/` to GitHub Pages. Pages is set to deploy from Actions in the repository settings.

## Working agreements with Gui

These were agreed during the sessions so far; follow them on the new machine too.

- **Language:** chat in Portuguese; everything in the repo in English.
- **Show options when the wish is vague.** For visual changes that aren't fully specified, build two or three contrasting options on an exploration page (`mockup/explorations/`) and let Gui pick, instead of guessing once.
- **Quality over speed.** First attempts that looked plain ("tosco", "sem brilho") were rejected; aim for polish: spacing, real-looking sample content, small delights.
- **Always give the link** (full `http://localhost:8000/...` URL, and the Pages URL once deployed) whenever something new is ready to look at, including inside any summary that ends the reply.
- **Commit and push only when asked.** "Não commite ainda" means keep changes local until Gui says so. One logical change per commit, descriptive messages.
- **Font and design options are pre-filtered** against the portal's real needs (e.g. fonts with real bold and italic, pt-BR accents, OFL).
- **Durable work goes into the repo**, never only into a temp folder.
- Gui sometimes sees a stale page because of browser cache; check that before assuming something is broken.
