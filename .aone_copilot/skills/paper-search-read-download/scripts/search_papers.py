#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
论文搜索脚本：支持 arXiv 与 ACM (https://dl.acm.org/)。通过 --source 或链接区分渠道，返回 JSON（不返回 HTML）。
Author: 是仪

渠道识别（根据链接即知用哪个渠道）：
- 含 arxiv.org/abs/ 或 arxiv.org/pdf/ -> arXiv
- 含 dl.acm.org/doi/ 或 dl.acm.org/action/doSearch -> ACM

示例链接：
  arXiv: https://arxiv.org/abs/2103.00020  https://arxiv.org/pdf/2103.00020.pdf
  ACM:   https://dl.acm.org/doi/10.1145/3536221.3558052  https://dl.acm.org/action/doSearch?AllField=...
"""
import argparse
import json
import os
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

# 保证可导入同目录下的 source_utils（ACM 不调用脚本，仅返回浏览器链接与提示）
_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)
try:
    import source_utils
except ImportError:
    source_utils = None

ACM_SEARCH_BASE = "https://dl.acm.org/action/doSearch"

ATOM_NS = "http://www.w3.org/2005/Atom"
ARXIV_NS = "http://arxiv.org/schemas/atom"
API_BASE = "https://export.arxiv.org/api/query"
USER_AGENT = "CursorPaperSkill/1.0 (https://cursor.com)"


def _text(elem):
    return (elem.text or "").strip() if elem is not None else ""


def _extract_arxiv_id(id_url):
    """从 Atom id 中提取 arXiv ID，如 http://arxiv.org/abs/2103.00020v1 -> 2103.00020"""
    if not id_url:
        return ""
    s = id_url.strip().rstrip("/")
    if "/abs/" in s:
        s = s.split("/abs/")[-1]
    if s.startswith("arxiv.org/abs/"):
        s = s.replace("arxiv.org/abs/", "")
    return s


def _parse_entry(entry):
    """解析单个 Atom entry 为论文数据字典。"""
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


def search(query, start=0, max_results=10, sort_by="relevance", sort_order="descending"):
    """调用 arXiv API 搜索，返回论文列表（字典列表）。"""
    params = {
        "search_query": query,
        "start": start,
        "max_results": min(max_results, 2000),
        "sortBy": sort_by,
        "sortOrder": sort_order,
    }
    url = API_BASE + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = resp.read().decode("utf-8", errors="replace")
    root = ET.fromstring(body)
    ns = {"atom": ATOM_NS}
    entries = root.findall("atom:entry", ns)
    if not entries:
        # 可能是错误 feed（单条 error entry）
        entries = root.findall(".//{%s}entry" % ATOM_NS)
    results = []
    for entry in entries:
        # 跳过错误条目（通常包含 atom:summary 中的错误信息，且无 arxiv id）
        p = _parse_entry(entry)
        if p.get("arxiv_id"):
            results.append(p)
    return results


def main():
    parser = argparse.ArgumentParser(
        description="Search papers (arXiv or ACM), output JSON. Use --source or pass a link to choose channel."
    )
    parser.add_argument("-q", "--query", required=True, help="Search query")
    parser.add_argument(
        "--source",
        choices=["arxiv", "acm"],
        default="arxiv",
        help="Channel: arxiv (default) or acm. See SKILL.md for link-based detection.",
    )
    parser.add_argument("--start", type=int, default=0, help="Start index for paging (default 0)")
    parser.add_argument("--max-results", type=int, default=10, help="Max results (default 10)")
    parser.add_argument(
        "--sort-by",
        choices=["relevance", "lastUpdatedDate", "submittedDate", "earliest", "latest", "downloaded", "cited"],
        default="relevance",
        help="Sort by: relevance (default), lastUpdatedDate, submittedDate (arXiv); earliest, latest, downloaded, cited (ACM)",
    )
    parser.add_argument(
        "--sort-order",
        choices=["ascending", "descending"],
        default="descending",
        help="Sort order (default descending)",
    )
    parser.add_argument(
        "--page-size",
        type=int,
        choices=[10, 20, 50],
        default=None,
        help="ACM only: results per page 10/20/50 (default from max-results)",
    )
    parser.add_argument("-o", "--output", help="Write JSON to file (default stdout)")
    args = parser.parse_args()
    try:
        sort_by = args.sort_by
        sort_order = args.sort_order
        if args.source == "arxiv" and sort_by in ("earliest", "latest", "downloaded", "cited"):
            sort_by = "submittedDate"
            sort_order = "ascending" if args.sort_by == "earliest" else "descending"
        if args.source == "acm":
            # ACM 返回 search_url，请直接使用浏览器操作（无登录限制，人机验证时用户配合）
            page_size = 20
            if args.page_size in (10, 20, 50):
                page_size = args.page_size
            page = args.start // page_size
            sort_lower = (sort_by or "relevance").lower()
            sort_val = "Relevance"
            if sort_lower in ("earliest", "latest", "downloaded", "cited"):
                sort_val = sort_lower.capitalize()
            params = {
                "AllField": args.query,
                "ContentItemType": "research-article",
                "expand": "all",
                "startPage": str(page),
                "pageSize": str(page_size),
                "sortBy": sort_val,
            }
            search_url = ACM_SEARCH_BASE + "?" + urllib.parse.urlencode(params)
            papers = [{
                "source": "acm",
                "search_url": search_url,
                "message": "请直接使用浏览器打开上方 search_url 进行搜索（无登录限制）。若出现人机验证，用户会配合完成，总共最多等待 5 分钟，每隔3秒钟查看下用户操作结果。",
            }]
        else:
            papers = search(
                query=args.query,
                start=args.start,
                max_results=args.max_results,
                sort_by=sort_by,
                sort_order=sort_order,
            )
        out = json.dumps(papers, ensure_ascii=False, indent=2)
        if args.output:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(out)
        else:
            print(out)
    except Exception as e:
        print(json.dumps({"error": str(e)}, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
