"""The article about five tool calls: its files exist, it is listed, and its numbers agree."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SLUG = "blog/ai-agent-tool-call-denied"
PAGE = (ROOT / SLUG / "index.html").read_text(encoding="utf-8")


def test_every_image_of_the_article_is_in_the_repository():
    names = re.findall(r'(?:src|srcset)="([^"/]+\.(?:gif|png))"', PAGE)
    assert len(names) == 3
    for name in [*names, "share.png"]:
        assert (ROOT / SLUG / name).is_file(), name


def test_the_article_is_in_the_blog_list_and_the_sitemap():
    assert f'href="/{SLUG}/"' in (ROOT / "blog" / "index.html").read_text(encoding="utf-8")
    assert f"https://bawbel.io/{SLUG}/" in (ROOT / "sitemap.xml").read_text(encoding="utf-8")


def test_the_table_has_two_allowed_and_three_denied_calls():
    assert PAGE.count("<td>Allowed</td>") == 2
    assert PAGE.count("<td>Denied</td>") == 3


def test_the_article_has_no_long_dash():
    assert "\u2013" not in PAGE and "\u2014" not in PAGE


def test_both_articles_have_what_a_search_engine_reads():
    for page in (ROOT / "blog").glob("*/index.html"):
        text = page.read_text(encoding="utf-8")
        address = f"https://bawbel.io/blog/{page.parent.name}/"
        title = re.search(r"<title>(.+?)</title>", text).group(1)
        description = re.search(r'<meta name="description" content="(.+?)">', text).group(1)
        data = json.loads(re.search(r'<script type="application/ld\+json">(.+?)</script>', text).group(1))
        assert len(title) <= 60, (page.parent.name, len(title))
        assert 70 <= len(description) <= 160, (page.parent.name, len(description))
        assert text.count("<h1>") == 1
        assert f'<link rel="canonical" href="{address}">' in text
        assert data["mainEntityOfPage"] == address
        assert data["image"] == address + "share.png"
        assert (page.parent / "share.png").is_file()
        assert all('alt="' in tag for tag in re.findall(r"<img [^>]+>", text))
