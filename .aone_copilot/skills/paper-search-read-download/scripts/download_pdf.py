#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
根据论文 ID 或链接下载 PDF，返回 JSON（不返回 HTML）。支持 arXiv 与 ACM，根据链接自动区分渠道。
Author: 是仪

根据链接即知用哪个渠道：
- https://arxiv.org/abs/2103.00020 或 https://arxiv.org/pdf/2103.00020.pdf -> arXiv
- https://dl.acm.org/doi/10.1145/3536221.3558052 -> ACM
"""
import argparse
import json
import os
import re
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

USER_AGENT = "CursorPaperSkill/1.0 (https://cursor.com)"
ARXIV_API = "https://export.arxiv.org/api/query"
ATOM_NS = "http://www.w3.org/2005/Atom"


def _normalize_arxiv_id(arxiv_id):
    """标准化 arXiv ID，用于 PDF URL。如 2103.00020v2 -> 2103.00020"""
    s = (arxiv_id or "").strip()
    # 去掉版本后缀用于 URL（arXiv 会重定向到最新版）
    s = re.sub(r"v\d+$", "", s, flags=re.IGNORECASE)
    return s


def get_pdf_url(arxiv_id):
    """返回该论文的 PDF 下载 URL。"""
    aid = _normalize_arxiv_id(arxiv_id)
    return "https://arxiv.org/pdf/{}.pdf".format(aid)


def _get_arxiv_title(arxiv_id):
    """通过 arXiv API 获取论文标题，失败返回 None。"""
    try:
        url = ARXIV_API + "?id_list=" + urllib.parse.quote(arxiv_id.strip())
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=15) as resp:
            root = ET.fromstring(resp.read().decode("utf-8", errors="replace"))
        for entry in root.findall(".//{%s}entry" % ATOM_NS):
            title_el = entry.find("{%s}title" % ATOM_NS)
            if title_el is not None and (title_el.text or "").strip():
                return (title_el.text or "").strip()
    except Exception:
        pass
    return None


def _sanitize_filename(title, max_len=200):
    """将论文标题转为安全文件名：去掉非法字符、截断长度。"""
    s = re.sub(r'[\\/:*?"<>|]', "_", title)
    s = re.sub(r"\s+", " ", s).strip()
    if len(s) > max_len:
        s = s[:max_len].rstrip()
    return s or "paper"


def download_pdf(arxiv_id, output_dir="pdfs"):
    """
    下载 PDF 到 output_dir，并重命名为论文标题.pdf（通过 arXiv API 取标题）。
    返回 dict: arxiv_id, pdf_url, saved_path, success, error(若失败)，成功时或有 title。
    """
    aid = _normalize_arxiv_id(arxiv_id)
    pdf_url = get_pdf_url(aid)
    os.makedirs(output_dir, exist_ok=True)
    filename = "{}.pdf".format(aid.replace("/", "_"))
    saved_path = os.path.join(output_dir, filename)
    result = {
        "arxiv_id": aid,
        "pdf_url": pdf_url,
        "saved_path": os.path.abspath(saved_path),
        "success": False,
        "error": None,
    }
    try:
        req = urllib.request.Request(pdf_url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = resp.read()
        with open(saved_path, "wb") as f:
            f.write(data)
        result["success"] = True
        # 重命名为论文名.pdf
        title = _get_arxiv_title(aid)
        if title:
            safe_name = _sanitize_filename(title) + ".pdf"
            new_path = os.path.join(output_dir, safe_name)
            if new_path != saved_path:
                try:
                    os.rename(saved_path, new_path)
                    result["saved_path"] = os.path.abspath(new_path)
                    result["title"] = title
                except Exception:
                    pass
    except Exception as e:
        result["error"] = str(e)
    return result


def main():
    parser = argparse.ArgumentParser(
        description="Download paper PDF (arXiv or ACM), output JSON. Channel from URL or --source."
    )
    parser.add_argument(
        "id_or_url",
        help="arXiv ID (e.g. 2103.00020), ACM DOI/URL (e.g. 10.1145/xxx or https://dl.acm.org/doi/...), or arxiv PDF URL",
    )
    parser.add_argument("--source", choices=["arxiv", "acm"], default=None, help="Force channel (default: auto from id_or_url)")
    parser.add_argument("--output-dir", default="pdfs", help="Directory to save PDF (default pdfs)")
    parser.add_argument("-o", "--output", help="Write result JSON to file (default stdout)")
    args = parser.parse_args()
    raw = args.id_or_url.strip()
    source = args.source
    if source is None and source_utils:
        source = source_utils.detect_source_from_url(raw)
    if source is None:
        source = "arxiv"
    try:
        if source == "acm":
            # ACM 返回 abstract_url，请直接使用浏览器下载（无登录限制，人机验证时用户配合）
            doi = source_utils.normalize_acm_doi(raw) if source_utils else ""
            if doi:
                abstract_url = ACM_BASE + "/doi/" + doi
            elif raw.strip().startswith("http") and "dl.acm.org" in raw:
                abstract_url = raw.strip().split("?")[0]
            else:
                res = {"source": "acm", "success": False, "error": "Invalid ACM DOI or URL", "abstract_url": "", "message": ""}
                out = json.dumps(res, ensure_ascii=False, indent=2)
                if args.output:
                    with open(args.output, "w", encoding="utf-8") as f:
                        f.write(out)
                else:
                    print(out)
                sys.exit(1)
            res = {
                "source": "acm",
                "abstract_url": abstract_url,
                "success": False,
                "saved_path": "",
                "message": "请直接使用浏览器打开 abstract_url 并使用浏览器内下载功能保存 PDF（无登录限制）。若出现人机验证，用户会配合完成，总共最多等待 5 分钟，每隔3秒钟查看下用户操作结果。下载完成后请将文件重命名为论文名字.pdf。",
            }
        else:
            arxiv_id = source_utils.normalize_arxiv_id(raw) if source_utils else raw
            if not arxiv_id:
                arxiv_id = raw
            res = download_pdf(arxiv_id, args.output_dir)
        out = json.dumps(res, ensure_ascii=False, indent=2)
        if args.output:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(out)
        else:
            print(out)
        sys.exit(0 if res.get("success") else 1)
    except Exception as e:
        print(
            json.dumps(
                {"id_or_url": raw, "success": False, "error": str(e)},
                ensure_ascii=False,
                indent=2,
            ),
            file=sys.stderr,
        )
        sys.exit(1)


if __name__ == "__main__":
    main()
