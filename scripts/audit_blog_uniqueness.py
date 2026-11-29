#!/usr/bin/env python3
"""Audit generated blog pages for repeated article content.

Run after scripts/generate_blog.py:
    python3 scripts/audit_blog_uniqueness.py
Optional strict mode exits non-zero when duplicate article fields are found:
    python3 scripts/audit_blog_uniqueness.py --strict
"""
from __future__ import annotations

import argparse
import collections
import json
import re
from html.parser import HTMLParser
from pathlib import Path


class ArticleParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = ""
        self.description = ""
        self.intro = ""
        self.headings = []
        self.paragraphs = []
        self._capture = None
        self._buffer = []
        self._in_article = False
        self._in_cta = False
        self._intro = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "meta" and attrs.get("name", "").lower() == "description":
            self.description = attrs.get("content", "")
        if tag == "article":
            self._in_article = True
        if tag == "div" and "cta" in attrs.get("class", "").split():
            self._in_cta = True
        if not self._in_article or self._in_cta:
            return
        if tag == "h1":
            self._capture, self._buffer = "title", []
        elif tag == "h2":
            self._capture, self._buffer = "heading", []
        elif tag == "p":
            self._intro = "article-intro" in attrs.get("class", "").split()
            self._capture, self._buffer = "paragraph", []

    def handle_endtag(self, tag):
        if tag == "div" and self._in_cta:
            self._in_cta = False
        if tag == "article":
            self._in_article = False
        if self._capture and tag in ("h1", "h2", "p"):
            value = normalize(" ".join(self._buffer))
            if value:
                if self._capture == "title":
                    self.title = value
                elif self._capture == "heading":
                    self.headings.append(value)
                elif self._capture == "paragraph":
                    self.paragraphs.append(value)
                    if self._intro:
                        self.intro = value
            self._capture = None
            self._buffer = []
            self._intro = False

    def handle_data(self, data):
        if self._capture:
            self._buffer.append(data)


def normalize(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip().casefold()


def duplicates(values):
    grouped = collections.defaultdict(list)
    for path, value in values:
        if value:
            grouped[value].append(path)
    return {value: paths for value, paths in grouped.items() if len(paths) > 1}


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--strict", action="store_true")
    cli.add_argument("--blog-dir", default="blog")
    cli.add_argument("--report", default="article-uniqueness-report.json", help="Write the complete audit report to this JSON file.")
    args = cli.parse_args()

    blog = Path(args.blog_dir)
    manifest = blog / "articles.json"
    if not manifest.exists():
        raise SystemExit(f"Missing {manifest}; run the blog generator first.")
    articles = json.loads(manifest.read_text(encoding="utf-8"))
    fields = collections.defaultdict(list)
    category_fields = collections.defaultdict(lambda: collections.defaultdict(list))
    category_counts = collections.Counter()
    missing_pages = []
    parsed_count = 0

    for item in articles:
        slug = item.get("slug", "")
        path = blog / slug / "index.html"
        category = item.get("category", "Uncategorised")
        category_counts[category] += 1
        if not path.is_file():
            missing_pages.append(slug)
            continue
        parser = ArticleParser()
        parser.feed(path.read_text(encoding="utf-8"))
        parsed_count += 1
        key = str(path)
        fields["titles"].append((key, normalize(parser.title)))
        fields["descriptions"].append((key, normalize(parser.description)))
        fields["introductions"].append((key, normalize(parser.intro)))
        fields["heading_sequences"].append((key, " | ".join(map(normalize, parser.headings))))
        category_fields[category]["titles"].append((key, normalize(parser.title)))
        category_fields[category]["descriptions"].append((key, normalize(parser.description)))
        category_fields[category]["introductions"].append((key, normalize(parser.intro)))
        category_fields[category]["heading_sequences"].append((key, " | ".join(map(normalize, parser.headings))))
        for index, paragraph in enumerate(parser.paragraphs):
            fields["body_paragraphs"].append((f"{key}#p{index+1}", normalize(paragraph)))
            category_fields[category]["body_paragraphs"].append((f"{key}#p{index+1}", normalize(paragraph)))

    report = {
        "manifest_articles": len(articles),
        "article_pages_found": parsed_count,
        "missing_pages": missing_pages,
        "category_counts": dict(sorted(category_counts.items())),
        "duplicate_counts": {},
        "duplicate_examples": {},
        "category_duplicate_counts": {},
    }
    duplicate_total = 0
    for field, values in fields.items():
        found = duplicates(values)
        report["duplicate_counts"][field] = sum(len(paths) - 1 for paths in found.values())
        duplicate_total += report["duplicate_counts"][field]
        report["duplicate_examples"][field] = [
            {"text": text[:220], "pages": paths[:8], "occurrences": len(paths)}
            for text, paths in sorted(found.items(), key=lambda pair: -len(pair[1]))[:10]
        ]

    for category, category_data in category_fields.items():
        report["category_duplicate_counts"][category] = {}
        for field, values in category_data.items():
            found = duplicates(values)
            report["category_duplicate_counts"][category][field] = sum(len(paths) - 1 for paths in found.values())

    report_text = json.dumps(report, indent=2, ensure_ascii=False)
    print(report_text)
    Path(args.report).write_text(report_text + "\n", encoding="utf-8")
    if args.strict and (duplicate_total or missing_pages or parsed_count != len(articles)):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
