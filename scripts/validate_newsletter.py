#!/usr/bin/env python3
"""Validate the public BSBA newsletter archive without network access."""
from __future__ import annotations
import json
import re
import sys
from datetime import date as date_type
from pathlib import Path
from xml.etree import ElementTree

ROOT=Path(__file__).resolve().parents[1]
NEWSLETTER=ROOT/"newsletter"
BASE_URL="https://pulkit12dhingra.github.io/Blog/"
PATH_RE=re.compile(r"^issues/(\d{4}-\d{2}-\d{2})\.html$")

def fail(message:str)->None:
    print(f"Newsletter validation failed: {message}",file=sys.stderr)
    raise SystemExit(1)

def main()->int:
    try:
        data=json.loads((NEWSLETTER/"issues.json").read_text(encoding="utf-8"))
    except (OSError,json.JSONDecodeError) as exc:
        fail(f"cannot read valid issues.json ({exc})")
    if data.get("schemaVersion")!=1:
        fail("schemaVersion must be 1")
    issues=data.get("issues")
    if not isinstance(issues,list) or not issues:
        fail("issues must be a non-empty array")
    dates=[]
    for i,item in enumerate(issues):
        if not isinstance(item,dict):
            fail(f"issue {i} must be an object")
        required=("date","title","summary","readingMinutes","wordCount","href","topics")
        missing=[key for key in required if key not in item]
        if missing:
            fail(f"issue {i} is missing {', '.join(missing)}")
        date=item["date"]
        if not isinstance(date,str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}",date):
            fail(f"issue {i} has invalid ISO date")
        try:
            date_type.fromisoformat(date)
        except ValueError:
            fail(f"issue {i} has impossible calendar date")
        href=item["href"]
        match=PATH_RE.fullmatch(href) if isinstance(href,str) else None
        if not match or match.group(1)!=date:
            fail(f"issue {date} must use issues/{date}.html")
        target=(NEWSLETTER/href).resolve()
        if NEWSLETTER.resolve() not in target.parents or not target.is_file():
            fail(f"issue file is missing or path escapes newsletter directory: {href}")
        if not isinstance(item["title"],str) or not item["title"].strip():
            fail(f"issue {date} has empty title")
        if not isinstance(item["summary"],str) or not item["summary"].strip():
            fail(f"issue {date} has empty summary")
        if not isinstance(item["readingMinutes"],int) or not 1<=item["readingMinutes"]<=60:
            fail(f"issue {date} has invalid readingMinutes")
        if not isinstance(item["wordCount"],int) or item["wordCount"]<0:
            fail(f"issue {date} has invalid wordCount")
        if not isinstance(item["topics"],list) or any(not isinstance(x,str) for x in item["topics"]):
            fail(f"issue {date} topics must be an array of strings")
        if "sections" in item and (not isinstance(item["sections"],list) or len(item["sections"])!=5):
            fail(f"issue {date} sections must contain exactly five headings")
        dates.append(date)
    if len(dates)!=len(set(dates)):
        fail("duplicate issue dates found")
    if dates!=sorted(dates,reverse=True):
        fail("issues must be sorted newest first")
    homepage=(ROOT/"index.html").read_text(encoding="utf-8")
    page=(NEWSLETTER/"index.html").read_text(encoding="utf-8")
    script=(NEWSLETTER/"newsletter.js").read_text(encoding="utf-8")
    if 'href="newsletter/"' not in homepage:
        fail("homepage is missing the Newsletter navigation link")
    if "issues.json" not in script or "textContent" not in script or "innerHTML" in script:
        fail("archive renderer must load the manifest and use safe DOM text rendering")
    if 'id="newsletter-archive"' not in page:
        fail("newsletter page is missing the archive region")
    try:
        sitemap=ElementTree.parse(ROOT/"sitemap.xml").getroot()
    except (OSError,ElementTree.ParseError) as exc:
        fail(f"sitemap.xml is invalid ({exc})")
    namespace="{http://www.sitemaps.org/schemas/sitemap/0.9}"
    locations={node.text.strip() for node in sitemap.findall(f".//{namespace}loc") if node.text}
    if BASE_URL+"newsletter/" not in locations:
        fail("newsletter archive URL is missing from sitemap")
    for date in dates:
        url=BASE_URL+f"newsletter/issues/{date}.html"
        if url not in locations:
            fail(f"issue URL is missing from sitemap: {url}")
    print(f"Newsletter archive valid: {len(issues)} issue(s); local issue files, manifest, navigation, and sitemap are consistent.")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
