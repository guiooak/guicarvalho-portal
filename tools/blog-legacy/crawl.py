#!/usr/bin/env python3
"""Mirror the public pages of guicarvalho.com.br (WordPress) into a static site.

Usage: python3 -I tools/blog-legacy/crawl.py <output-dir> <cache-dir>

- Seeds from the home page and every Yoast sitemap, then follows same-host links.
- Saves each page as <path>/index.html and every same-host asset at its own path.
- Rewrites same-host URLs to relative paths that work from file:// and any static host.
- Drops WordPress/third-party scripts; pages load assets/legacy.js instead.
"""
import hashlib
import html
import json
import os
import posixpath
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ORIGIN = "https://guicarvalho.com.br"
HOSTS = {"guicarvalho.com.br", "www.guicarvalho.com.br"}
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
SKIP_PREFIXES = ("/wp-admin", "/wp-json", "/wp-login", "/xmlrpc.php", "/comments/feed",
                 "/wp-includes/wlwmanifest.xml", "/feed", "/rss", "/cdn-cgi")
FEED_PATHS = {"/feed", "/feed/", "/rss", "/rss/", "/comments/feed/"}
PAGE_EXTS = {"", ".html", ".htm", ".php"}

OUT, CACHE = sys.argv[1], sys.argv[2]
os.makedirs(CACHE, exist_ok=True)


def fetch(url, ua=UA):
    key = hashlib.sha1((ua + url).encode()).hexdigest()
    path = os.path.join(CACHE, key)
    if os.path.exists(path):
        with open(path, "rb") as f:
            meta = json.loads(f.readline())
            return meta["status"], meta["type"], meta["url"], f.read()
    req = urllib.request.Request(urllib.parse.quote(url, safe=":/?=&%#+,;@~!$'()*"), headers={"User-Agent": ua})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            status, ctype, final, body = r.status, r.headers.get("Content-Type", ""), r.url, r.read()
    except urllib.error.HTTPError as e:
        status, ctype, final, body = e.code, e.headers.get("Content-Type", ""), url, b""
    except Exception as e:  # network error: report, don't cache
        print(f"  ! {url}: {e}")
        return 0, "", url, b""
    with open(path, "wb") as f:
        f.write((json.dumps({"status": status, "type": ctype, "url": final}) + "\n").encode())
        f.write(body)
    time.sleep(0.15)
    return status, ctype, final, body


def norm(url, base):
    """Absolute URL for a reference, or None for non-http references."""
    url = html.unescape(url.strip())
    if not url or url.startswith(("#", "mailto:", "tel:", "javascript:", "data:")):
        return None
    if url.startswith("//"):
        url = "https:" + url
    url = urllib.parse.urljoin(base, url)
    if not url.startswith(("http://", "https://")):
        return None
    return url


def is_local(url):
    return urllib.parse.urlsplit(url).hostname in HOSTS


def kind(url):
    """'page', 'asset', 'feed' or None (skip) for a same-host URL."""
    p = urllib.parse.urlsplit(url)
    path = urllib.parse.unquote(p.path) or "/"
    if path in FEED_PATHS:
        return "feed"
    if path.startswith(SKIP_PREFIXES) or path.rstrip("/").endswith("/feed"):
        return None
    ext = posixpath.splitext(path)[1].lower()
    if ext in PAGE_EXTS:
        if p.query:  # search results, replytocom, ?p= shortlinks: dynamic
            return None
        return "page"
    return "asset"


def local_path(url):
    """Output path (relative to OUT) for a same-host URL."""
    k = kind(url)
    path = urllib.parse.unquote(urllib.parse.urlsplit(url).path) or "/"
    if k == "feed":
        return "feed.xml"
    if k == "page":
        if not path.endswith("/"):
            path += "/"
        return path.lstrip("/") + "index.html"
    return path.lstrip("/")


def rel(target, from_file):
    r = posixpath.relpath(target, posixpath.dirname(from_file) or ".")
    return urllib.parse.quote(r, safe="/%._-~")


pages, assets, seen = [], set(), set()
queue = []


def enqueue(url):
    url = urllib.parse.urldefrag(url)[0]
    p = urllib.parse.urlsplit(url)
    url = urllib.parse.urlunsplit(("https", "guicarvalho.com.br", p.path or "/", p.query, ""))
    k = kind(url)
    if k == "asset":
        assets.add(urllib.parse.urlunsplit(("https", "guicarvalho.com.br", p.path, "", "")))
    elif k == "page" and url not in seen:
        seen.add(url)
        queue.append(url)
    return url


# ---------------------------------------------------------------- seeds
enqueue(ORIGIN + "/")
_, _, _, idx = fetch(ORIGIN + "/sitemap_index.xml")
for sm in re.findall(rb"<loc>([^<]+)</loc>", idx):
    _, _, _, body = fetch(sm.decode())
    for loc in re.findall(rb"<loc>([^<]+)</loc>", body):
        enqueue(html.unescape(loc.decode()))

URL_ATTR = re.compile(r'''(\s(?:href|src|data-image-src|action|poster|data-src)\s*=\s*)(["'])(.*?)\2''', re.S | re.I)
SRCSET_ATTR = re.compile(r'''(\ssrcset\s*=\s*)(["'])(.*?)\2''', re.S | re.I)
CSS_URL = re.compile(r'''url\(\s*(["']?)([^"')]+)\1\s*\)''', re.I)

# ---------------------------------------------------------------- crawl
redirects = {}
while queue:
    url = queue.pop(0)
    status, ctype, final, body = fetch(url)
    print(f"{status} {url}")
    if status != 200 or "text/html" not in ctype:
        continue
    final = urllib.parse.urlunsplit(urllib.parse.urlsplit(final)._replace(scheme="https", netloc="guicarvalho.com.br"))
    if final.rstrip("/") != url.rstrip("/"):
        redirects[url] = final
        enqueue(final)
        continue
    text = body.decode("utf-8", "replace")
    pages.append((url, text))
    for m in URL_ATTR.finditer(text):
        u = norm(m.group(3), url)
        if u and is_local(u):
            enqueue(u)
    for m in SRCSET_ATTR.finditer(text):
        for part in m.group(3).split(","):
            u = norm(part.strip().split(" ")[0], url)
            if u and is_local(u):
                enqueue(u)
    for m in CSS_URL.finditer(text):
        u = norm(m.group(2), url)
        if u and is_local(u):
            enqueue(u)

page_urls = {u for u, _ in pages}
# links that are broken on the live site but whose target is obvious
ALIASES = {ORIGIN + "/entre-em-contato/": ORIGIN + "/contato/"}


def map_url(raw, base, from_file):
    """Replacement for a URL found in a page, or None to leave it as is."""
    u = norm(raw, base)
    if not u or not is_local(u):
        return None
    u, frag = urllib.parse.urldefrag(u)
    p = urllib.parse.urlsplit(u)
    u = urllib.parse.urlunsplit(("https", "guicarvalho.com.br", p.path or "/", p.query, ""))
    k = kind(u)
    if k == "page":
        u = redirects.get(u, u)
        u = ALIASES.get(u, u)
        if u not in page_urls:
            # the live theme has root-relative links written without a leading
            # slash (href="sobre-o-guilherme-carvalho"), broken on paged URLs
            if not raw.startswith(("http", "/", ".")) and base != ORIGIN + "/":
                return map_url(raw, ORIGIN + "/", from_file)
            return None
    elif k is None:
        return None
    out = rel(local_path(u), from_file)
    return out + ("#" + frag if frag else "")


# ---------------------------------------------------------------- assets (+ CSS deps)
def save(path, data):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "wb") as f:
        f.write(data)


done_assets = set()
pending = sorted(assets)
while pending:
    a = pending.pop()
    if a in done_assets:
        continue
    done_assets.add(a)
    status, ctype, _, body = fetch(a)
    if status != 200:
        print(f"  asset {status} {a}")
        continue
    lp = local_path(a)
    if lp.endswith(".css"):
        css = body.decode("utf-8", "replace")

        def css_sub(m, a=a, lp=lp):
            u = norm(m.group(2), a)
            if not u or not is_local(u):
                return m.group(0)
            u = urllib.parse.urlunsplit(urllib.parse.urlsplit(u)._replace(query="", fragment=""))
            if u not in done_assets:
                pending.append(u)
            frag = urllib.parse.urlsplit(norm(m.group(2), a)).fragment
            return f'url("{rel(local_path(u), lp)}{"#" + frag if frag else ""}")'

        body = CSS_URL.sub(css_sub, css).encode()
    save(lp, body)

# Google Fonts (Roboto) served locally
_, _, _, gcss = fetch("https://fonts.googleapis.com/css?family=Roboto:400,300,700")
gcss = gcss.decode()
for i, furl in enumerate(sorted(set(re.findall(r"url\((https://fonts\.gstatic\.com/[^)]+)\)", gcss)))):
    _, _, _, fbody = fetch(furl)
    name = f"roboto-{i}{posixpath.splitext(urllib.parse.urlsplit(furl).path)[1]}"
    save(f"assets/fonts/{name}", fbody)
    gcss = gcss.replace(furl, name)
save("assets/fonts/roboto.css", gcss.encode())

# RSS feed snapshot
_, _, _, feed = fetch(ORIGIN + "/feed/")
save("feed.xml", feed)

# ---------------------------------------------------------------- pages
DROP_LINK = re.compile(
    r"<link[^>]+rel=['\"](?:pingback|EditURI|wlwmanifest|https://api\.w\.org/|shortlink|dns-prefetch|manifest|profile)['\"][^>]*>\s*"
    r"|<link[^>]+type=['\"](?:application/json\+oembed|text/xml\+oembed|application/json)['\"][^>]*>\s*"
    r"|<link[^>]+rel=['\"]alternate['\"][^>]+(?:comments/feed|/feed/\")[^>]*>\s*",
    re.I)
SCRIPT = re.compile(r"<script\b([^>]*)>(.*?)</script>\s*", re.S | re.I)
GFONTS = re.compile(r"<link[^>]+fonts\.googleapis\.com[^>]*>", re.I)
EMBED_IFRAME = re.compile(r"<iframe[^>]*class=\"wp-embedded-content\"[^>]*>\s*</iframe>", re.I)
PARALLAX = re.compile(r'(<div[^>]*class="parallax-window"[^>]*?data-image-src=")([^"]+)("[^>]*)>', re.I)
FB_SDK_DIV = re.compile(r'<div id="fb-root"></div>\s*', re.I)

# Static search page: the "Viva" category archive with its listing swapped for
# an empty grid that assets/legacy.js fills from assets/search-index.js.
_archive = dict(pages)[ORIGIN + "/br/category/viva/"]
_search = re.sub(
    r"<h4>Categoria:.*?</nav></div>",
    '<h4>Resultados da busca por: <span id="legacy-search-term"></span></h4>'
    '<div class="row" id="legacy-search-results"></div>',
    _archive, count=1, flags=re.S)
_search = re.sub(r"<title>.*?</title>", "<title>Busca - Gui Carvalho Blog</title>", _search, count=1, flags=re.S)
_search = re.sub(r'(<body[^>]*class=")[^"]*', r"\1search search-results", _search, count=1)
pages.append((ORIGIN + "/busca/", _search))

index = []
for url, text in pages:
    lp = local_path(url)
    t = text
    # Share buttons (Facebook/X/LinkedIn SDK widgets) are left out of the copy
    t = re.sub(r'(<li[^>]*>\s*)?<div class="sfsi_Sicons".*?IN/Share[^>]*></script>\s*</div>\s*</div>\s*</div>(\s*</li>)?',
               "", t, flags=re.S)
    t = SCRIPT.sub(lambda m: m.group(0) if "ld+json" in m.group(1) else "", t)
    t = DROP_LINK.sub("", t)
    t = GFONTS.sub(lambda m: f"<link rel='stylesheet' id='ultrabootstrap-googlefonts-css' href='{rel('assets/fonts/roboto.css', lp)}' type='text/css' media='all' />", t)
    t = EMBED_IFRAME.sub("", t)
    t = FB_SDK_DIV.sub("", t)
    # parallax.js replacement: a fixed background on the same element
    t = PARALLAX.sub(lambda m: f'{m.group(1)}{m.group(2)}{m.group(3)} style="background-image:url(\'{m.group(2)}\')">', t)
    # theme script added these classes at runtime
    t = t.replace('<div class="nav-previous"><a ', '<div class="nav-previous"><a class="btn btn-collored-dark" ')
    t = t.replace('<div class="nav-next"><a ', '<div class="nav-next"><a class="btn btn-collored-dark" ')

    def attr_sub(m, url=url, lp=lp):
        if m.group(3).startswith("https://guicarvalho.com.br/?s") or "{search_term" in m.group(3):
            return m.group(0)
        name = m.group(1).strip().lower()
        if name.startswith("action"):
            u = norm(m.group(3), url)
            if u and is_local(u) and urllib.parse.urlsplit(u).path in ("", "/"):
                return f'{m.group(1)}{m.group(2)}{rel("busca/index.html", lp)}{m.group(2)}'
            return m.group(0)
        r = map_url(m.group(3), url, lp)
        return m.group(0) if r is None else f"{m.group(1)}{m.group(2)}{r}{m.group(2)}"

    def srcset_sub(m, url=url, lp=lp):
        parts = []
        for part in m.group(3).split(","):
            bits = part.strip().split(" ", 1)
            r = map_url(bits[0], url, lp)
            parts.append(" ".join([r or bits[0]] + bits[1:]))
        return f"{m.group(1)}{m.group(2)}{', '.join(parts)}{m.group(2)}"

    def css_sub(m, url=url, lp=lp):
        r = map_url(m.group(2), url, lp)
        return m.group(0) if r is None else f"url('{r}')"

    # rewrite only inside tags, never canonical/og meta (they keep the original URLs)
    def tag_sub(m):
        tag = m.group(0)
        if re.match(r"<(meta|link[^>]+rel=['\"](canonical|next|prev)['\"])", tag, re.I):
            return tag
        tag = URL_ATTR.sub(attr_sub, tag)
        tag = SRCSET_ATTR.sub(srcset_sub, tag)
        tag = CSS_URL.sub(css_sub, tag)
        return tag

    t = re.sub(r"<[a-zA-Z][^>]*>", tag_sub, t)
    t = re.sub(r"(<style[^>]*>)(.*?)(</style>)", lambda m: m.group(1) + CSS_URL.sub(css_sub, m.group(2)) + m.group(3), t, flags=re.S)
    t = re.sub(r"(<body[^>]*>)", r'\1\n<a href="#" class="back-to-top"> <span class="glyphicon glyphicon-menu-up" aria-hidden="true"></span></a>', t, count=1)
    root = rel("index.html", lp)[: -len("index.html")]
    t = t.replace("</head>", f"<link rel='stylesheet' id='legacy-css' href='{root}assets/legacy.css' type='text/css' media='all' />\n</head>", 1)
    t = t.replace("</body>", f'<script src="{root}assets/search-index.js" defer></script>\n'
                             f'<script src="{root}assets/legacy.js" defer></script>\n</body>', 1)
    t = t.replace("<html ", f'<html data-root="{root}" ', 1)
    save(lp, t.encode())

    # search index: posts only (single post pages carry the "single-post" body class)
    if re.search(r'<body[^>]*class="[^"]*\bsingle-post\b', text):
        title = re.search(r'<meta property="og:title" content="([^"]*)"', text)
        desc = re.search(r'<meta property="og:description" content="([^"]*)"', text)
        img = re.search(r'<meta property="og:image" content="([^"]*)"', text)
        date = re.search(r'"datePublished":"([^"]+)"', text)
        content = re.search(r'<div class="entry-content">(.*?)</article>', text, re.S)
        plain = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", content.group(1) if content else "")))
        index.append({
            "url": lp,
            "title": re.sub(r" - Gui Carvalho Blog$", "", html.unescape(title.group(1))) if title else lp,
            "excerpt": html.unescape(desc.group(1)) if desc else plain[:200],
            "image": local_path(img.group(1)) if img and is_local(img.group(1)) and kind(img.group(1)) == "asset" else "",
            "date": date.group(1)[:10] if date else "",
            "text": plain,
        })

index.sort(key=lambda p: p["date"], reverse=True)
save("assets/search-index.js", ("window.LEGACY_SEARCH_INDEX = " + json.dumps(index, ensure_ascii=False) + ";\n").encode())
print(f"\n{len(pages)} pages, {len(done_assets)} assets, {len(index)} posts indexed, {len(redirects)} redirects")

# Hand-written additions (assets/legacy.js, assets/legacy.css)
STATIC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
for name in os.listdir(STATIC):
    with open(os.path.join(STATIC, name), "rb") as f:
        save(f"assets/{name}", f.read())
