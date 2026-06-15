#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
根据论文 ID 或链接获取单篇阅读详情，返回 JSON（不返回 HTML）。支持 arXiv 与 ACM，根据链接自动区分渠道。
Author: 是仪

根据链接即知用哪个渠道：
- https://arxiv.org/abs/2103.00020 -> arXiv
- https://dl.acm.org/doi/10.1145/3536221.3558052 -> ACM
"""
import argparse
import json
import os
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)
try:
    import source_utils
except ImportError:
    source_utils = None

ACM_BASE = "https://dl.acm.org"

ATOM_NS = "http://www.w3.org/2005/Atom"
ARXIV_NS = "http://arxiv.org/schemas/atom"
API_BASE = "https://export.arxiv.org/api/query"
USER_AGENT = "CursorPaperSkill/1.0 (https://cursor.com)"


def _text(elem):
    return (elem.text or "").strip() if elem is not None else ""


def _extract_arxiv_id(id_url):
    if not id_url:
        return ""
    s = id_url.strip().rstrip("/")
    if "/abs/" in s:
        s = s.split("/abs/")[-1]
    if s.startswith("arxiv.org/abs/"):
        s = s.replace("arxiv.org/abs/", "")
    return s


def _parse_entry(entry):
    paper = {
        "arxiv_id": "",
        "title": "",
        "authors": [],
        "summary": "",
        "published": "",
        "updated": "",
        "pdf_url": "",
        "abstract_url": "",
        "categories": [],
        "comment": "",
        "doi": "",
        "journal_ref": "",
    }
    for child in entry:
        tag = child.tag.replace("{%s}" % ATOM_NS, "").replace("{%s}" % ARXIV_NS, "")
        if tag == "id":
            paper["abstract_url"] = _text(child)
            paper["arxiv_id"] = _extract_arxiv_id(paper["abstract_url"])
        elif tag == "title":
            paper["title"] = _text(child)
        elif tag == "summary":
            paper["summary"] = _text(child)
        elif tag == "published":
            paper["published"] = _text(child)
        elif tag == "updated":
            paper["updated"] = _text(child)
        elif tag == "author":
            name_el = child.find("{%s}name" % ATOM_NS)
            if name_el is not None:
                paper["authors"].append(_text(name_el))
        elif tag == "category" and child.get("scheme", "").endswith("atom"):
            term = child.get("term", "")
            if term:
                paper["categories"].append(term)
        elif tag == "link":
            href = child.get("href", "")
            rel = child.get("rel", "")
            title = child.get("title", "")
            if rel == "alternate" and "abstract" not in title.lower():
                if not paper["abstract_url"]:
                    paper["abstract_url"] = href
            elif title == "pdf" or (rel == "related" and "pdf" in (title + href).lower()):
                paper["pdf_url"] = href
        elif "comment" in tag:
            paper["comment"] = _text(child)
        elif "doi" in tag:
            paper["doi"] = _text(child)
        elif "journal_ref" in tag:
            paper["journal_ref"] = _text(child)
    return paper


def get_paper_detail(arxiv_id):
    """通过 id_list 获取单篇论文详情，返回单条论文字典。"""
    url = API_BASE + "?id_list=" + urllib.parse.quote(arxiv_id.strip())
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = resp.read().decode("utf-8", errors="replace")
    root = ET.fromstring(body)
    entries = root.findall(".//{%s}entry" % ATOM_NS)
    for entry in entries:
        p = _parse_entry(entry)
        if p.get("arxiv_id"):
            return p
    return None


def main():
    parser = argparse.ArgumentParser(
        description="Get paper detail by ID or URL (arXiv/ACM), output JSON. Channel from URL or --source."
    )
    parser.add_argument(
        "id_or_url",
        help="arXiv ID (e.g. 2103.00020), ACM DOI (e.g. 10.1145/xxx), or full URL (arxiv.org/abs/..., dl.acm.org/doi/...)",
    )
    parser.add_argument(
        "--source",
        choices=["arxiv", "acm"],
        default=None,
        help="Force channel (default: auto-detect from id_or_url)",
    )
    parser.add_argument("-o", "--output", help="Write JSON to file (default stdout)")
    args = parser.parse_args()
    raw = args.id_or_url.strip()
    source = args.source
    if source is None and source_utils:
        source = source_utils.detect_source_from_url(raw)
    if source is None:
        source = "arxiv"
    try:
        if source == "acm":
            # ACM 返回 abstract_url，请直接使用浏览器操作（无登录限制，人机验证时用户配合）
            doi = source_utils.normalize_acm_doi(raw) if source_utils else ""
            if doi:
                abstract_url = ACM_BASE + "/doi/" + doi
            elif raw.strip().startswith("http") and "dl.acm.org" in raw:
                abstract_url = raw.strip().split("?")[0]
            else:
                out = json.dumps({"error": "Invalid ACM DOI or URL", "doi_or_url": raw}, ensure_ascii=False, indent=2)
                print(out, file=sys.stderr)
                sys.exit(1)
            paper = {
                "source": "acm",
                "abstract_url": abstract_url,
                "message": "请直接使用浏览器打开 abstract_url 查看详情（无登录限制）。若出现人机验证，用户会配合完成，总共最多等待 5 分钟，每隔3秒钟查看下用户操作结果。",
            }
        else:
            arxiv_id = source_utils.normalize_arxiv_id(raw) if source_utils else raw
            if not arxiv_id:
                arxiv_id = raw
            paper = get_paper_detail(arxiv_id)
            if paper is None:
                out = json.dumps({"error": "Paper not found", "arxiv_id": arxiv_id}, ensure_ascii=False, indent=2)
                print(out, file=sys.stderr)
                sys.exit(1)
        out = json.dumps(paper, ensure_ascii=False, indent=2)
        if args.output:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(out)
        else:
            print(out)
    except Exception as e:
        print(json.dumps({"error": str(e), "id_or_url": raw}, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
