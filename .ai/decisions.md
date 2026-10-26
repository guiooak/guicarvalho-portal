# Gui Carvalho Portal — Decision Log

Every decision that shapes the portal, with the reason behind it, in one place. The detailed specs live in the plans; this file is the index and the "why".

- [plans/architecture.md](plans/architecture.md): stack, data model, i18n, auth, comments, newsletter, migration, infrastructure.
- [plans/visual-direction.md](plans/visual-direction.md): the visual brief, palette, type, logo, illustrations.
- [plans/mockup.md](plans/mockup.md): phase 1 (the static mockup), its structure, quality bar and handover to Rails.
- [handoff.md](handoff.md): how to pick the project up on another machine, plus the working agreements.

Dates are 2026. "pt" is the Portuguese site (`/br/`), "en" the English one (`/en/`).

## 1. Product and stack

| Decision | Why |
|---|---|
| Replace the WordPress blog at guicarvalho.com.br with a personal portal: **Blog**, **Apps**, **About**. | One home for writing and the apps Gui builds. |
| **Rails 8 + Postgres**, server-side rendered, Hotwire, importmap, Propshaft. Firebase was considered and rejected. | SEO for public pages; no Node toolchain; content ownership. |
| **Plain modern CSS + vendored Open Props.** No Tailwind (explicitly not wanted), no preprocessor, no build step. | The mockup's CSS is copied into Rails unchanged. |
| **Kamal 2 on a VPS**, Cloudflare in front, R2 for files and backups. | Simple, cheap, portable. |
| **pt-BR and en**, locale as the first URL segment (`/br/…`, `/en/…`), extensible to more languages by configuration. Current WordPress URLs (`/br/<category>/<slug>/`) are kept or 301'd. | No SEO loss on migration. |
| **Google-only sign-in** (readers to comment, admin by email allowlist). No passwords. | Less spam, nothing to leak. |
| **Newsletter subscribers live in the app's Postgres**; SendGrid is only the transport (Mail Send API in batches, Event Webhook for status). Double opt-in. Sends are manual, never automatic. | Owning the list; switching providers never means migrating it. |
| Importing the current subscribers (< 50) is **deferred**; Gui will provide the list. | — |

## 2. Repository conventions

- Everything written into the repo is in **English** (code, docs, plans, commit messages, identifiers). Only user-facing translated content is in Portuguese. Gui chats in Portuguese.
- Plans and decisions live in `.ai/`.
- Commit messages end with a `Co-Authored-By:` line for the AI assistant when it made the commit.

## 3. Visual identity (2026-10-17/18)

Full details and values in [plans/visual-direction.md](plans/visual-direction.md).

| Decision | Chosen over |
|---|---|
| Clean white base with **"subtly fun and light"** touches. References liked: kentcdodds.com, aliabdaal.com. | jamesclear, maggieappleton (too sober), joshwcomeau (too playful), brittanychiang (too dark), creator/coach sites (too boxy). |
| **No mascot.** Fun comes from flat illustrated objects, color, hand-drawn touches and CSS micro-interactions. | A character. |
| Start fresh: nothing from the old blog's identity (stick-figure logo, "vai com medo mesmo" motto, photo hero, parachute). | — |
| **Nunito Sans** only (variable, self-hosted). Fonts are only proposed if they have real 400–700 weights, true italics, full pt-BR accents and an OFL license. | Figtree, Atkinson Hyperlegible Next; Varela Round was rejected for lacking bold/italic. |
| **Sage green** accent (light `#527752`, dark `#a5c5a5`), **pure gray** neutrals, `#0c0c0c` dark background. | Forest, emerald, Irish, lime; green-tinted, warm and cool grays. |
| **Automatic dark mode** (`prefers-color-scheme`) plus a toggle. | — |
| Logo: **acorn with a small leaf** + mixed-weight lowercase "**gui**carvalho". | Other acorn/leaf variants. |
| **Flat illustrations** (sage 600/200 + 800 details, no outlines), drawn in-house as SVG and shown as round "stickers". | Line, duotone, sticker, doodle, 3D. |
| Post covers: **original photos**; posts without one get an automatic **typographic cover** (title on sage + category object), also used as the OG image. | Duotone, illustrated, no cover. |

## 4. Layout: the "Caderno" notebook (2026-10-19)

The first card-grid layout was rejected as too plain. Five concepts were prototyped (`mockup/explorations/`: Bento, Revista, Linha do tempo, Caderno, Índice); **Caderno** won:

- Dotted notebook paper as the page background (dots kept faint).
- Posts are **polaroids** taped to the page, tilted, straightening on hover.
- Illustrations are round **stickers**; summaries and asides are yellow **post-its**; navigation cards are **index cards**.
- A hand-drawn **scribble** under a key word ("Oi, eu sou o **Gui**."). No 👋 emoji.

Lesson that became a working rule: when Gui can't put a visual wish into words, build several concrete options on an exploration page and let him react.

## 5. Mockup refinements after `mockup-v1` (2026-10-19 → 10-26)

### Navigation and header
- Menu: **Início / Blog / Apps / Sobre** (Home / Blog / Apps / About). "Início" was added to the menu.
- Active menu item: a **hand-drawn underline flipped vertically** (it curves like a smile), drawn in on page load. Tried and dropped: the same arch as the heading scribble (too repetitive next to "Oi, eu sou o Gui."), a highlighter, a hand-drawn circle, a leaf dot.
- Menu links have **no hover background or pill**, only the lighter scribble.
- Extra space between the language switch and the search icon.

### Content
- The About page (biography, fact sheet, random facts, gift note, social links) was rewritten with Gui's current story through many small rounds. Social links open in a new tab. Commit history has the exact wording decisions.
- Apps intro: "Feitos para resolver algum problema meu, ou não. Mas sempre por diversão. Todos abertos para usar, e com o código no GitHub."
- Home post-it "Quem escreve aqui": Mineiro de Ipatinga / Engenheiro front-end / Marido da Joice / Papai da Elisa / Bateria, forró e surfe.

### Categories and icons
- Each of the 15 categories has **its own icon** (sprout, target, heart, trophy, bulb, clover, mug, chat, flag, laughing face, suitcase, rocket, clock, music note, book). Seven were drawn for this.
- **Coaching was renamed Produtividade** (en: Productivity), at `/br/produtividade/` and `/en/productivity/`.
- In English, the category **Viva is "Living"**, because "Life" is the name of the Vida group.

### English site
- **The pt site is the reference; the en site only translates it.** Same pages, sections and layout; special cases are handled one by one. All 23 posts and 15 categories have English titles, slugs and excerpts (`tools/mockup/gen/en_data.py`); English category and tag pages exist.
- The post page's language note is written in the *other* language ("Also in English" on the pt post, "Também em Português" on the en post).

### Mockup navigation
- The mockup has **one real post page per locale**; every other post link points to it (`post_links.py`), so any post opens while testing.

## 6. Blog groups: Vida and Tech (2026-10-23)

| Decision | Why |
|---|---|
| The blog has **two groups of the same weight: Vida and Tech** (en: Life and Tech). Every current post is Vida; Tech is for code and front-end posts. Each category belongs to one group; tech categories: Front-end, React, Rails, Ferramentas (Tools). | Gui has a CS degree and wants tech posts highlighted without ranking them above the rest. |
| **Home:** one band per group, stacked. Each band shows its newest post big (photo + post-it summary), then a row of the next four. The Tech band is graph paper edge to edge. | Chosen as "B + C" from the options in `mockup/explorations/blog-grupos.html` (open notebook, featured + ruled list, two bands). |
| **Tech posts get a printed code screenshot** instead of a photo (`code-shot.css`): a dark editor window with a real-looking, syntax-colored snippet, taped with yellow tape. | A first version with an icon on graph paper was called ugly and lifeless. |
| **Blog:** a Tudo · Vida · Tech switch above the category filters, tech categories in the filters, and a wall mixed by date. **Group pages** `/br/vida/`, `/br/tech/` (en `/en/life/`, `/en/tech/`) and one page per tech category. | — |
| **Tech stays hidden until the first tech post is published** and Gui switches it on in the admin ("Grupos do blog" panel). Hidden means the site looks as it does today. The post editor has a Group field. | Launch without an empty section. |
| The mockup shows both states with a yellow state switch ("Seção Tech: Visível / Oculta"). The five Tech posts in the mockup are **made up**, only to validate the layout. | — |

## 7. Newsletter

- Subscribers choose what they get with **two hand-drawn tick boxes: Vida and Tech**, both ticked by default; at least one must stay ticked. Picked from three options (`mockup/explorations/newsletter-escolha.html`); a pill radio group was rejected as ugly.
- The choice only appears when Tech is on; until then everyone gets everything, and existing subscribers keep both.
- The confirmation page and email state the choice; the new-post email names the post's group and links to "Mudar o que recebo"; unsubscribing offers to come back for only one group.
- Admin: subscribers show what they receive (filterable); a send goes to the post's group plus those who get everything.
- **The note is no longer printed on every page.** The header's "Newsletter" button, the footer's post-it button and the phone menu open it as a **modal `<dialog>`**: it blocks the page (no clicks, no scroll) and closes with ×, Esc or a click on the backdrop.
- Motion: the note **falls swaying like a loose sheet of paper (0.95 s)** and lands tilted; on close a **gust of wind blows it off to the right (0.375 s)** after a small pull-back. The backdrop **fades and blurs in/out in 0.6 s**. With reduced motion it simply fades. (Times were halved from 1.9 s / 0.75 s at Gui's request.)

## 8. Footer: the notebook's back cover (2026-10-23)

- Chosen from three options (`mockup/explorations/rodape.html`: back cover, farewell note, big signature): a **dark sage block edge to edge** with rounded top corners, faint dots, a giant almost invisible acorn, the sign-off "Obrigado por folhear o caderno.", a yellow post-it button for the newsletter, and Portal / Blog (Vida, Tech, Buscar, RSS) / Redes columns with social glyphs.
- Bottom row: ©, link to the other language version, **Privacy policy · Cookie policy** (pages not written yet, links are `#`), "Feito com Rails, CSS puro e um pouco de café ☕", and an **admin link that only renders for Gui when signed in as admin**.

## 9. Tooling and publishing

| Decision | Why |
|---|---|
| The mockup HTML is **generated by Python scripts in `tools/mockup/gen`** (standard library only, Python 3.12+), with the WordPress data in `tools/mockup/data/wp`. Edit the scripts and regenerate; don't hand-edit generated pages. CSS, JS and images in `mockup/assets` are hand-written. | The scripts first lived in a temp folder that macOS wiped; they were rebuilt from the session history and are now committed. |
| `tools/mockup/serve.py` serves the mockup on port 8000 **with caching off**; asset URLs also carry a `?v=` version. | Browsers kept stale CSS/JS and showed broken pages after changes. |
| **GitHub Pages** publishes `/mockup` on every push to `main` that touches it (`.github/workflows/mockup-pages.yml`): https://guiooak.github.io/guicarvalho-portal/ | A shareable link and a backup of the mockup. |
| Tags: `mockup-v1` (first approved version, milestone 7) and `mockup-v2` (after the About, menu, icon and English rounds). Later work is on `main`. | Reference points for phase 2. |

## 10. Open items

- Privacy and cookie policy pages (footer links point to `#`).
- Import the < 50 WordPress subscribers (Gui will send the list).
- The real Tech posts (the five in the mockup are placeholders).
- Phase 2: create the Rails app and port the mockup (see [plans/mockup.md](plans/mockup.md), "Handover to phase 2", and [plans/architecture.md](plans/architecture.md), "Suggested phases").
