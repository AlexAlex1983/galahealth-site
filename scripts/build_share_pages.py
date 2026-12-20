"""
Builds one small share page per news article: news/<slug>.html.

LinkedIn, X and other sites read the preview picture from a page's og:image tag
and never run JavaScript, so article.html?p=<slug> always shows the default card.
Each share page carries the article's own title, summary and picture, then sends
visitors straight on to article.html?p=<slug> with JavaScript (no meta refresh or
canonical, because some link-preview bots follow those to the default card).

Picture used: `ogImage` from data/news.json if set (best at 1200x630), else `image`,
else the site default. Run: python scripts/build_share_pages.py
"""
import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://galahealth.org"
DEFAULT_IMG = "assets/img/og-default.png"


def slugify(title):
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:80]


def abs_url(path):
    path = path.split("?")[0]
    return path if path.startswith("http") else f"{SITE}/{path.lstrip('/')}"


def page(a, slug):
    e = lambda s: html.escape(s or "", quote=True)
    img = a.get("ogImage") or a.get("image") or DEFAULT_IMG
    size = ('\n  <meta property="og:image:width" content="1200">'
            '\n  <meta property="og:image:height" content="630">') if a.get("ogImage") or img == DEFAULT_IMG else ""
    target = f"../article.html?p={slug}"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>{e(a['title'])} — GALA Health</title>
  <meta name="description" content="{e(a.get('summary'))}">
  <meta name="robots" content="noindex, follow">
  <meta property="og:title" content="{e(a['title'])}">
  <meta property="og:description" content="{e(a.get('summary'))}">
  <meta property="og:type" content="article">
  <meta property="og:url" content="{SITE}/news/{slug}.html">
  <meta property="og:site_name" content="GALA Health">
  <meta property="og:image" content="{e(abs_url(img))}">{size}
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:site" content="@GALA_Health">
  <meta name="twitter:image" content="{e(abs_url(img))}">
  <script>location.replace("{target}");</script>
</head>
<body><p><a href="{target}">{e(a['title'])}</a></p></body>
</html>
"""


def main():
    news = json.load(open(os.path.join(ROOT, "data", "news.json")))
    out = os.path.join(ROOT, "news")
    os.makedirs(out, exist_ok=True)
    for a in news:
        slug = a.get("slug") or slugify(a["title"])
        with open(os.path.join(out, f"{slug}.html"), "w") as f:
            f.write(page(a, slug))
        print(f"news/{slug}.html")


if __name__ == "__main__":
    main()
