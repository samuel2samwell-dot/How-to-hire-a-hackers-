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
import hashlib
import itertools
import difflib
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


def simhash64(value: str) -> int:
    words = re.findall(r"[a-z0-9]+", normalize(value))
    shingles = [" ".join(words[i:i+3]) for i in range(max(1, len(words)-2))]
    vector = [0] * 64
    for shingle in shingles:
        hashed = int.from_bytes(hashlib.blake2b(shingle.encode("utf-8"), digest_size=8).digest(), "big")
        for bit in range(64):
            vector[bit] += 1 if (hashed >> bit) & 1 else -1
    return sum((1 << bit) for bit, score in enumerate(vector) if score >= 0)


def near_duplicate_paragraphs(records, threshold=0.92):
    fingerprints = [(section, path, text, simhash64(text)) for section, path, text in records]
    buckets = collections.defaultdict(list)
    for idx, (section, path, text, fingerprint) in enumerate(fingerprints):
        for band in range(4):
            value = (fingerprint >> (band * 16)) & 0xffff
            buckets[(section, band, value)].append(idx)
    candidates = set()
    for members in buckets.values():
        if len(members) > 250:
            continue
        for left, right in itertools.combinations(members, 2):
            if fingerprints[left][1] != fingerprints[right][1]:
                candidates.add((min(left, right), max(left, right)))
    matches = []
    for left, right in candidates:
        section_a, path_a, text_a, hash_a = fingerprints[left]
        section_b, path_b, text_b, hash_b = fingerprints[right]
        if section_a != section_b or (hash_a ^ hash_b).bit_count() > 4:
            continue
        similarity = difflib.SequenceMatcher(None, normalize(text_a), normalize(text_b), autojunk=False).ratio()
        if similarity >= threshold:
            matches.append({"section": section_a + 1, "pages": [path_a, path_b], "similarity": round(similarity, 3), "text": normalize(text_a)[:180]})
    return sorted(matches, key=lambda item: -item["similarity"])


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
    paragraph_records = collections.defaultdict(list)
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
            if index >= 3:
                paragraph_records[category].append((index, key, paragraph))

    report = {
        "manifest_articles": len(articles),
        "article_pages_found": parsed_count,
        "missing_pages": missing_pages,
        "category_counts": dict(sorted(category_counts.items())),
        "duplicate_counts": {},
        "duplicate_examples": {},
        "category_duplicate_counts": {},
        "near_duplicate_body_paragraphs": {},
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

    all_near = []
    for category, records in paragraph_records.items():
        matches = near_duplicate_paragraphs(records)
        report["near_duplicate_body_paragraphs"][category] = {
            "count": len(matches),
            "examples": matches[:5],
        }
        all_near.extend((category, match) for match in matches)
    report["near_duplicate_body_paragraphs"]["total"] = len(all_near)
    report["near_duplicate_body_paragraphs"]["examples"] = [
        {"category": category, **match} for category, match in all_near[:30]
    ]

    report_text = json.dumps(report, indent=2, ensure_ascii=False)
    print(report_text)
    Path(args.report).write_text(report_text + "\n", encoding="utf-8")
    if args.strict and (duplicate_total or report["near_duplicate_body_paragraphs"]["total"] or missing_pages or parsed_count != len(articles)):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
