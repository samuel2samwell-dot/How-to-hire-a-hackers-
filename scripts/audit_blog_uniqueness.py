#!/usr/bin/env python3
"""Global, exhaustive article uniqueness audit with streamed near-duplicate pairs."""
from __future__ import annotations
import argparse, bisect, collections, difflib, heapq, json, math, re
from fractions import Fraction
from html.parser import HTMLParser
from pathlib import Path

def norm(s): return re.sub(r"\s+", " ", s).strip().casefold()

class Parser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title=self.description=self.intro=""
        self.headings=[]; self.paragraphs=[]
        self.article=False; self.cta=False; self.capture=None; self.buf=[]; self.is_intro=False
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if tag=="meta" and a.get("name","").lower()=="description": self.description=a.get("content","")
        if tag=="article": self.article=True
        if tag=="div" and "cta" in a.get("class","").split(): self.cta=True
        if not self.article or self.cta: return
        if tag=="h1": self.capture="title"; self.buf=[]
        elif tag=="h2": self.capture="heading"; self.buf=[]
        elif tag=="p":
            self.capture="paragraph"; self.buf=[]; self.is_intro="article-intro" in a.get("class","").split()
    def handle_data(self, data):
        if self.capture: self.buf.append(data)
    def handle_endtag(self, tag):
        if tag=="div" and self.cta: self.cta=False
        if tag=="article": self.article=False
        if self.capture and tag in ("h1","h2","p"):
            value=norm(" ".join(self.buf))
            if self.capture=="title": self.title=value
            elif self.capture=="heading":
                if value: self.headings.append(value)
            else:
                self.paragraphs.append(value)
                if self.is_intro: self.intro=value
            self.capture=None; self.buf=[]; self.is_intro=False

def dupes(values):
    d=collections.defaultdict(list)
    for path,value in values:
        if value: d[value].append(path)
    return {v:p for v,p in d.items() if len(p)>1}

def length_bounds(b, threshold):
    if threshold<=0: return 0, 2**63-1
    if b==0: return 0,0
    p,q=Fraction.from_float(math.nextafter(threshold,0.0)).as_integer_ratio()
    return max(0,(p*b+2*q-p-1)//(2*q-p)), max(b,b*(2*q-p)//p)

def scan(records, threshold, outfile, progress):
    # Collapse identical paragraph strings before similarity comparisons. Every
    # matching unique-text pair is expanded back to its full occurrence pairs.
    groups = collections.OrderedDict()
    for rec in records:
        groups.setdefault(rec["text"], []).append(rec)
    unique = list(groups.items())

    buckets = collections.defaultdict(list)
    lengths = []
    matches = 0
    visits = 0
    calls = 0
    examples = []
    outfile.parent.mkdir(parents=True, exist_ok=True)

    def emit_pair(out, left, right, ratio):
        nonlocal matches
        row = {
            "left": {"page": left["page"], "paragraph": left["paragraph"], "category": left["category"]},
            "right": {"page": right["page"], "paragraph": right["paragraph"], "category": right["category"]},
            "similarity": ratio,
            "left_text_preview": left["text"][:180],
            "right_text_preview": right["text"][:180],
        }
        out.write(json.dumps(row, ensure_ascii=False) + "\n")
        matches += 1
        if len(examples) < 30:
            examples.append({
                "left_page": left["page"], "right_page": right["page"],
                "left_paragraph": left["paragraph"], "right_paragraph": right["paragraph"],
                "left_category": left["category"], "right_category": right["category"],
                "similarity": round(ratio, 6), "text": right["text"][:220],
            })

    with outfile.open("w", encoding="utf-8") as out:
        for i, (s, occurrences) in enumerate(unique):
            lo, hi = length_bounds(len(s), threshold)
            eligible_lengths = lengths[bisect.bisect_left(lengths, lo):bisect.bisect_right(lengths, hi)]
            # Each length bucket is already ordered by unique-text index.
            prior = heapq.merge(*(buckets[n] for n in eligible_lengths))
            matcher = difflib.SequenceMatcher(None, "", s, autojunk=False)

            for j in prior:
                visits += 1
                matcher.set_seq1(unique[j][0])
                calls += 1
                ratio = matcher.ratio()
                if ratio >= threshold:
                    left_group = unique[j][1]
                    for left in left_group:
                        for right in occurrences:
                            emit_pair(out, left, right, ratio)

            # Every pair within an identical-text group has ratio exactly 1.
            if len(occurrences) > 1 and 1.0 >= threshold:
                for left_index in range(len(occurrences)):
                    for right_index in range(left_index + 1, len(occurrences)):
                        emit_pair(out, occurrences[left_index], occurrences[right_index], 1.0)

            if len(buckets[len(s)]) == 0:
                bisect.insort(lengths, len(s))
            buckets[len(s)].append(i)

            if progress and (i + 1) % progress == 0:
                print(
                    f"Unique texts {i + 1:,}/{len(unique):,}; "
                    f"occurrences={len(records):,}; candidates={visits:,}; "
                    f"exact ratios={calls:,}; expanded matches={matches:,}",
                    flush=True,
                )

    possible_unique = len(unique) * (len(unique) - 1) // 2
    possible_occurrences = len(records) * (len(records) - 1) // 2
    return {
        "paragraph_occurrences": len(records),
        "unique_paragraph_texts": len(unique),
        "all_possible_unique_text_pairs": possible_unique,
        "all_possible_occurrence_pairs": possible_occurrences,
        "candidate_visits": visits,
        "full_ratio_calls": calls,
        "candidate_reduction_percent": round((1 - visits / possible_unique) * 100, 3) if possible_unique else 0,
        "qualifying_pairs": matches,
        "threshold": threshold,
        "pairs_file": str(outfile),
    }, examples

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--strict",action="store_true"); ap.add_argument("--blog-dir",default="blog")
    ap.add_argument("--report",default="article-uniqueness-report.json")
    ap.add_argument("--pairs-report",default="near-duplicate-paragraph-pairs.jsonl")
    ap.add_argument("--threshold",type=float,default=.92); ap.add_argument("--progress-every",type=int,default=5000)
    a=ap.parse_args()
    if not 0<=a.threshold<=1: ap.error("--threshold must be between 0 and 1")
    blog=Path(a.blog_dir); manifest=blog/"articles.json"
    if not manifest.exists(): raise SystemExit(f"Missing {manifest}; run generator first.")
    items=json.loads(manifest.read_text(encoding="utf-8"))
    fields=collections.defaultdict(list); cats=collections.defaultdict(lambda:collections.defaultdict(list))
    counts=collections.Counter(); missing=[]; records=[]; parsed=0
    for item in items:
        slug=item.get("slug",""); path=blog/slug/"index.html"; cat=item.get("category","Uncategorised"); counts[cat]+=1
        if not path.is_file(): missing.append(slug); continue
        p=Parser(); p.feed(path.read_text(encoding="utf-8")); parsed+=1; key=str(path)
        vals={"titles":norm(p.title),"descriptions":norm(p.description),"introductions":norm(p.intro),
              "heading_sequences":" | ".join(p.headings)}
        for field,value in vals.items(): fields[field].append((key,value)); cats[cat][field].append((key,value))
        for n,para in enumerate(p.paragraphs):
            pk=f"{key}#p{n+1}"; fields["body_paragraphs"].append((pk,para)); cats[cat]["body_paragraphs"].append((pk,para))
            if n>=3: records.append({"page":key,"paragraph":n+1,"category":cat,"text":para})
    report={"manifest_articles":len(items),"article_pages_found":parsed,"missing_pages":missing,
            "category_counts":dict(sorted(counts.items())),"duplicate_counts":{},"duplicate_examples":{},
            "category_duplicate_counts":{}}
    total=0
    for field,values in fields.items():
        found=dupes(values); count=sum(len(v)-1 for v in found.values()); report["duplicate_counts"][field]=count; total+=count
        report["duplicate_examples"][field]=[{"text":v[:220],"pages":paths[:8],"occurrences":len(paths)}
            for v,paths in sorted(found.items(),key=lambda x:-len(x[1]))[:10]]
    for cat,data in cats.items():
        report["category_duplicate_counts"][cat]={}
        for field,values in data.items(): report["category_duplicate_counts"][cat][field]=sum(len(v)-1 for v in dupes(values).values())
    stats,examples=scan(records,a.threshold,Path(a.pairs_report),a.progress_every)
    report["near_duplicate_body_paragraphs"]={**stats,"examples":examples}
    report["duplicate_total"]=total
    report["audit_passed"]=not(total or stats["qualifying_pairs"] or missing or parsed!=len(items))
    text=json.dumps(report,indent=2,ensure_ascii=False); print(text)
    Path(a.report).write_text(text+"\n",encoding="utf-8")
    if a.strict and not report["audit_passed"]: raise SystemExit(1)

if __name__=="__main__": main()
