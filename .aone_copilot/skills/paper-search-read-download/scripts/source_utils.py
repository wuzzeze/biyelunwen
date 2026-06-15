#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
渠道识别：根据 URL 或标识符判断使用 arXiv 还是 ACM。供 search_papers / get_paper_detail / download_pdf 使用。
Author: 是仪
"""
import re

SOURCE_ARXIV = "arxiv"
SOURCE_ACM = "acm"

# 用于判断渠道的 URL 特征（带链接的示例见 SKILL.md）
ARXIV_URL_PATTERNS = (
    "arxiv.org/abs/",
    "arxiv.org/pdf/",
    "export.arxiv.org/",
)
ACM_URL_PATTERNS = (
    "dl.acm.org/doi/",
    "dl.acm.org/action/doSearch",
)


def detect_source_from_url(url_or_id):
    """
    根据链接或 ID 判断渠道。
    - 若包含 dl.acm.org/doi/ 或 dl.acm.org/action/doSearch -> acm
    - 若包含 arxiv.org/abs/ 或 arxiv.org/pdf/ 或为纯数字 ID（如 2103.00020）-> arxiv
    - 若为 DOI 形如 10.1145/xxx 或 10.5555/xxx（无 http）-> acm
    """
    if not url_or_id:
        return None
    s = (url_or_id or "").strip()
    for p in ACM_URL_PATTERNS:
        if p in s:
            return SOURCE_ACM
    for p in ARXIV_URL_PATTERNS:
        if p in s:
            return SOURCE_ARXIV
    # DOI 格式（ACM）：10.1145/xxx 或 10.5555/xxx
    if re.match(r"^10\.(1145|5555)/", s):
        return SOURCE_ACM
    # 纯 arXiv ID：数字.数字 或 分类/数字
    if re.match(r"^[\d.]+$", s) or re.match(r"^[a-z-]+/\d+", s, re.I):
        return SOURCE_ARXIV
    return None


def normalize_arxiv_id(url_or_id):
    """从 URL 或 ID 提取 arXiv ID。支持 /abs/xxx、/pdf/xxx.pdf、纯 ID。"""
    if not url_or_id:
        return ""
    s = (url_or_id or "").strip().rstrip("/")
    if "/pdf/" in s:
        s = s.split("/pdf/")[-1]
    if "/abs/" in s:
        s = s.split("/abs/")[-1]
    if "arxiv.org/abs/" in s:
        s = s.replace("arxiv.org/abs/", "")
    s = s.split("?")[0]
    if s.endswith(".pdf"):
        s = s[:-4]
    return s


def normalize_acm_doi(url_or_id):
    """从 URL 或 ID 提取 ACM DOI（如 10.1145/3536221.3558052）。"""
    if not url_or_id:
        return ""
    s = (url_or_id or "").strip().rstrip("/")
    if "dl.acm.org/doi/" in s:
        s = s.split("dl.acm.org/doi/")[-1]
    s = s.split("?")[0]
    if re.match(r"^10\.(1145|5555)/", s):
        return s
    return ""
