#!/usr/bin/env python3
"""
东南大学硕士论文LaTeX自动化检查工具
用法: python latex_check.py [--root DIR] [--format text|json] [--verbose]
默认: 当前目录
"""

import argparse
import glob
import json
import os
import re
import sys
from collections import defaultdict

# ============================================================
# 颜色输出工具
# ============================================================

class Colors:
    """终端颜色常量"""
    RED = "\033[91m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    GREEN = "\033[92m"
    BOLD = "\033[1m"
    RESET = "\033[0m"

SEVERITY_COLORS = {
    "Critical": Colors.RED,
    "Major": Colors.YELLOW,
    "Minor": Colors.BLUE,
    "Info": Colors.GREEN,
}

SEVERITY_SYMBOLS = {
    "Critical": "🔴",
    "Major": "🟡",
    "Minor": "🔵",
    "Info": "🟢",
}


def colored(text, color):
    """返回带颜色的字符串"""
    return f"{color}{text}{Colors.RESET}"


# ============================================================
# 工具函数
# ============================================================

def find_tex_files(root):
    """递归查找所有 .tex 文件（排除注释/备份目录）"""
    tex_files = []
    chapters_dir = os.path.join(root, "chapters")
    # 优先查找 chapters/ 目录
    if os.path.isdir(chapters_dir):
        for f in sorted(glob.glob(os.path.join(chapters_dir, "*.tex"))):
            tex_files.append(f)
    # 也查找根目录的 main.tex
    main_tex = os.path.join(root, "main.tex")
    if os.path.isfile(main_tex) and main_tex not in tex_files:
        tex_files.append(main_tex)
    return tex_files


def read_file_lines(filepath):
    """安全读取文件的所有行"""
    try:
        with open(filepath, "r", encoding="utf-8", errors="replace") as f:
            return f.readlines()
    except (IOError, OSError):
        return []


def is_comment_line(line):
    """判断是否为注释行（忽略前导空格）"""
    stripped = line.lstrip()
    return stripped.startswith("%")


def in_math_env(line):
    """简单判断行是否可能处于数学环境中"""
    # 检查行内 $...$ 或 \[...\] 或 math/equation/align 环境
    if re.search(r'\$.*\$', line):
        return True
    if re.search(r'\\\[', line) or re.search(r'\\\]', line):
        return True
    math_envs = ["equation", "align", "align*", "gather", "gather*", "multline", "eqnarray"]
    for env in math_envs:
        if f"\\begin{{{env}}}" in line or f"\\end{{{env}}}" in line:
            return True
    return False


# ============================================================
# 检查模块
# ============================================================

def check_figure_paths(root, tex_files, verbose=False):
    """
    检查图片路径有效性。
    从所有.tex文件中提取 \\includegraphics 的路径，验证文件是否存在。
    """
    issues = []
    valid_count = 0
    invalid_paths = []

    # 匹配 \includegraphics[...]{path} 或 \includegraphics{path}
    pattern = re.compile(r'\\includegraphics\s*(?:\[.*?\])?\s*\{([^}]+)\}')

    for tex_file in tex_files:
        lines = read_file_lines(tex_file)
        rel_tex = os.path.relpath(tex_file, root)

        for lineno, line in enumerate(lines, 1):
            is_comment = is_comment_line(line)
            for match in pattern.finditer(line):
                img_path = match.group(1).strip()

                # 尝试多种路径解析方式
                candidates = [
                    os.path.join(root, img_path),
                    os.path.join(os.path.dirname(tex_file), img_path),
                ]
                # 如果没有扩展名，尝试常见图片扩展
                if not os.path.splitext(img_path)[1]:
                    for ext in [".pdf", ".png", ".jpg", ".jpeg", ".eps"]:
                        candidates.append(os.path.join(root, img_path + ext))
                        candidates.append(os.path.join(os.path.dirname(tex_file), img_path + ext))

                found = any(os.path.isfile(c) for c in candidates)

                if is_comment:
                    # 注释中的路径，仅在verbose模式报告
                    if not found and verbose:
                        issues.append({
                            "severity": "Info",
                            "file": rel_tex,
                            "line": lineno,
                            "message": f"注释中的图片路径不存在: {img_path}",
                        })
                else:
                    if found:
                        valid_count += 1
                    else:
                        invalid_paths.append(img_path)
                        issues.append({
                            "severity": "Critical",
                            "file": rel_tex,
                            "line": lineno,
                            "message": f"图片文件不存在: {img_path}",
                        })

    return {
        "check": "figure_paths",
        "title": "图片路径检查",
        "valid_count": valid_count,
        "invalid_count": len(invalid_paths),
        "invalid_paths": invalid_paths,
        "issues": issues,
    }


def check_cross_references(root, tex_files, verbose=False):
    """
    检查交叉引用一致性。
    提取所有 \\label 和 \\ref/\\eqref，检查是否匹配。
    """
    issues = []
    labels = {}  # label_name -> (file, line)
    refs = {}    # ref_name -> [(file, line), ...]

    label_pattern = re.compile(r'\\label\{([^}]+)\}')
    ref_pattern = re.compile(r'\\(?:eq)?ref\{([^}]+)\}')

    # 合法的 label 前缀
    valid_prefixes = {"chp:", "sec:", "fig:", "tab:", "eq:", "alg:", "subsec:", "lst:"}

    for tex_file in tex_files:
        lines = read_file_lines(tex_file)
        rel_tex = os.path.relpath(tex_file, root)

        for lineno, line in enumerate(lines, 1):
            if is_comment_line(line):
                continue

            # 提取 label
            for m in label_pattern.finditer(line):
                lbl = m.group(1)
                if lbl in labels:
                    issues.append({
                        "severity": "Major",
                        "file": rel_tex,
                        "line": lineno,
                        "message": f"重复的label定义: {lbl} (首次出现在 {labels[lbl][0]}:{labels[lbl][1]})",
                    })
                else:
                    labels[lbl] = (rel_tex, lineno)

            # 提取 ref
            for m in ref_pattern.finditer(line):
                r = m.group(1)
                if r not in refs:
                    refs[r] = []
                refs[r].append((rel_tex, lineno))

    # 检查悬空引用（ref 没有对应 label）
    for ref_name, locations in refs.items():
        if ref_name not in labels:
            for loc_file, loc_line in locations:
                issues.append({
                    "severity": "Critical",
                    "file": loc_file,
                    "line": loc_line,
                    "message": f"悬空引用: \\ref{{{ref_name}}} 没有对应的 \\label",
                })

    # 检查未被引用的 label
    for lbl_name, (lbl_file, lbl_line) in labels.items():
        if lbl_name not in refs:
            issues.append({
                "severity": "Minor",
                "file": lbl_file,
                "line": lbl_line,
                "message": f"未被引用的label: {lbl_name}",
            })

    # 检查 label 命名规范
    for lbl_name, (lbl_file, lbl_line) in labels.items():
        has_valid_prefix = any(lbl_name.startswith(p) for p in valid_prefixes)
        if not has_valid_prefix:
            issues.append({
                "severity": "Minor",
                "file": lbl_file,
                "line": lbl_line,
                "message": f"label命名不规范（缺少前缀 chp:/sec:/fig:/tab:/eq:/alg:）: {lbl_name}",
            })

    return {
        "check": "cross_references",
        "title": "交叉引用检查",
        "label_count": len(labels),
        "ref_count": len(refs),
        "issues": issues,
    }


def check_citations(root, tex_files, verbose=False):
    """
    检查参考文献引用一致性。
    从.tex提取 \\cite/\\citen，解析 reference.bib。
    """
    issues = []
    cited_keys = {}  # key -> [(file, line), ...]
    bib_keys = {}    # key -> set of fields

    # 匹配 \cite{key1,key2,...} 和 \citen{key}
    cite_pattern = re.compile(r'\\(?:cite|citen)\{([^}]+)\}')

    # 提取所有 cite key
    for tex_file in tex_files:
        lines = read_file_lines(tex_file)
        rel_tex = os.path.relpath(tex_file, root)

        for lineno, line in enumerate(lines, 1):
            if is_comment_line(line):
                continue
            for m in cite_pattern.finditer(line):
                keys_str = m.group(1)
                for key in keys_str.split(","):
                    key = key.strip()
                    if not key:
                        continue
                    if key not in cited_keys:
                        cited_keys[key] = []
                    cited_keys[key].append((rel_tex, lineno))

    # 解析 bib 文件
    bib_file = os.path.join(root, "reference.bib")
    if not os.path.isfile(bib_file):
        issues.append({
            "severity": "Critical",
            "file": "reference.bib",
            "line": 0,
            "message": "reference.bib 文件不存在",
        })
    else:
        bib_content = "".join(read_file_lines(bib_file))
        # 匹配 @type{key, ...}
        entry_pattern = re.compile(r'@\w+\s*\{\s*([^,\s]+)\s*,', re.IGNORECASE)
        field_pattern = re.compile(r'^\s*(\w+)\s*=', re.MULTILINE)

        # 简易 bib 解析：逐个 entry
        entries = re.split(r'(?=@\w+\s*\{)', bib_content)
        for entry in entries:
            entry = entry.strip()
            if not entry:
                continue
            m = entry_pattern.match(entry)
            if m:
                bib_key = m.group(1)
                fields = set(f.lower() for f in field_pattern.findall(entry))
                bib_keys[bib_key] = fields

        # 检查 cite key 是否在 bib 中存在
        for key, locations in cited_keys.items():
            if key not in bib_keys:
                for loc_file, loc_line in locations:
                    issues.append({
                        "severity": "Critical",
                        "file": loc_file,
                        "line": loc_line,
                        "message": f"引用的文献key未在bib中定义: {key}",
                    })

        # 检查未被引用的 bib 条目
        for bib_key, fields in bib_keys.items():
            if bib_key not in cited_keys:
                issues.append({
                    "severity": "Minor",
                    "file": "reference.bib",
                    "line": 0,
                    "message": f"bib条目未被引用: {bib_key}",
                })

            # 检查必要字段
            required_fields = {"title", "author", "year"}
            missing = required_fields - fields
            if missing:
                issues.append({
                    "severity": "Major",
                    "file": "reference.bib",
                    "line": 0,
                    "message": f"bib条目 {bib_key} 缺少必要字段: {', '.join(sorted(missing))}",
                })

    return {
        "check": "citations",
        "title": "参考文献检查",
        "cited_count": len(cited_keys),
        "bib_count": len(bib_keys),
        "issues": issues,
    }


def check_unicode_math(root, tex_files, verbose=False):
    """
    检测 .tex 文件中的 Unicode 数学符号。
    这些符号应替换为对应的 LaTeX 命令。
    """
    issues = []
    # Unicode数学符号及其LaTeX替代
    unicode_map = {
        "∈": "\\in",
        "∉": "\\notin",
        "×": "\\times",
        "⌊": "\\lfloor",
        "⌋": "\\rfloor",
        "⌈": "\\lceil",
        "⌉": "\\rceil",
        "→": "\\rightarrow / \\to",
        "←": "\\leftarrow",
        "≤": "\\leq",
        "≥": "\\geq",
        "≠": "\\neq",
        "∞": "\\infty",
        "∑": "\\sum",
        "∏": "\\prod",
        "∫": "\\int",
        "⊙": "\\odot",
        "⊕": "\\oplus",
        "∘": "\\circ",
    }
    # 构建正则模式
    chars = "|".join(re.escape(c) for c in unicode_map)
    pattern = re.compile(f"({chars})")

    for tex_file in tex_files:
        lines = read_file_lines(tex_file)
        rel_tex = os.path.relpath(tex_file, root)

        for lineno, line in enumerate(lines, 1):
            if is_comment_line(line):
                continue
            for m in pattern.finditer(line):
                char = m.group(1)
                issues.append({
                    "severity": "Major",
                    "file": rel_tex,
                    "line": lineno,
                    "message": f"Unicode数学符号 '{char}' 应替换为 {unicode_map[char]}",
                })

    return {
        "check": "unicode_math",
        "title": "Unicode数学符号检查",
        "issues": issues,
    }


def check_subscript_superscript(root, tex_files, verbose=False):
    """
    检测可能缺少 _ 或 ^ 的下标/上标模式。
    例如 \\mathbf{X}{trend} 应为 \\mathbf{X}_{trend}
    """
    issues = []

    # 检测类似 \mathbf{X}{trend} 的模式（缺少 _）
    # 即: } 紧接着 { 但中间没有 _ 或 ^
    pattern_missing_sub = re.compile(r'(\\\w+\{[^}]*\})\{([^}]+)\}')

    # 数学环境追踪
    math_env_begin = re.compile(r'\\begin\{(equation|align|align\*|gather|gather\*|multline)\}')
    math_env_end = re.compile(r'\\end\{(equation|align|align\*|gather|gather\*|multline)\}')

    for tex_file in tex_files:
        lines = read_file_lines(tex_file)
        rel_tex = os.path.relpath(tex_file, root)
        in_math = False

        for lineno, line in enumerate(lines, 1):
            if is_comment_line(line):
                continue

            if math_env_begin.search(line):
                in_math = True
            if math_env_end.search(line):
                in_math = False

            # 仅在数学环境或行内公式中检查
            check_line = in_math or '$' in line
            if not check_line:
                continue

            for m in pattern_missing_sub.finditer(line):
                cmd = m.group(1)
                suffix = m.group(2)
                full = m.group(0)
                # 排除合法的嵌套命令，如 \frac{a}{b}
                legitimate_cmds = ["\\frac", "\\tfrac", "\\dfrac", "\\binom",
                                   "\\stackrel", "\\overset", "\\underset",
                                   "\\begin", "\\end", "\\text", "\\mathrm",
                                   "\\textbf", "\\textit", "\\mbox"]
                cmd_name = re.match(r'(\\\w+)', cmd)
                if cmd_name and cmd_name.group(1) in legitimate_cmds:
                    continue
                issues.append({
                    "severity": "Major",
                    "file": rel_tex,
                    "line": lineno,
                    "message": f"可能缺少下标符号 '_': {full} → 是否应为 {cmd}_{{{suffix}}}?",
                })

    return {
        "check": "subscript_superscript",
        "title": "下标/上标语法检查",
        "issues": issues,
    }


def check_table_format(root, tex_files, verbose=False):
    """
    检查表格规范：
    - 是否使用三线表（toprule/midrule/bottomrule）
    - 是否包含竖线分隔符
    - caption 是否在 tabular 之前
    """
    issues = []

    tabular_begin = re.compile(r'\\begin\{tabular\}\s*\{([^}]+)\}')
    has_toprule = re.compile(r'\\toprule')
    has_midrule = re.compile(r'\\midrule')
    has_bottomrule = re.compile(r'\\bottomrule')

    for tex_file in tex_files:
        lines = read_file_lines(tex_file)
        rel_tex = os.path.relpath(tex_file, root)
        content = "".join(lines)

        # 查找表格环境
        table_env = re.compile(
            r'\\begin\{table\}(.*?)\\end\{table\}', re.DOTALL
        )
        for m in table_env.finditer(content):
            table_content = m.group(1)
            # 计算起始行号
            start_pos = m.start()
            start_line = content[:start_pos].count('\n') + 1

            # 检查竖线
            tab_m = tabular_begin.search(table_content)
            if tab_m:
                col_def = tab_m.group(1)
                if '|' in col_def:
                    issues.append({
                        "severity": "Minor",
                        "file": rel_tex,
                        "line": start_line,
                        "message": f"表格列定义包含竖线 '|'，建议使用三线表: {{{col_def}}}",
                    })

            # 检查三线表规范
            has_three_rules = (
                has_toprule.search(table_content) and
                has_midrule.search(table_content) and
                has_bottomrule.search(table_content)
            )
            if tab_m and not has_three_rules:
                issues.append({
                    "severity": "Minor",
                    "file": rel_tex,
                    "line": start_line,
                    "message": "表格未使用完整的三线表规范（需包含 \\toprule, \\midrule, \\bottomrule）",
                })

            # 检查 caption 位置
            caption_pos = table_content.find("\\caption")
            tabular_pos = table_content.find("\\begin{tabular}")
            if caption_pos >= 0 and tabular_pos >= 0 and caption_pos > tabular_pos:
                issues.append({
                    "severity": "Minor",
                    "file": rel_tex,
                    "line": start_line,
                    "message": "表格的 \\caption 应放在 \\begin{tabular} 之前",
                })

    return {
        "check": "table_format",
        "title": "表格规范检查",
        "issues": issues,
    }


def check_reference_format(root, tex_files, verbose=False):
    """
    检查交叉引用的格式规范：
    - 第~\\ref{chp:}~章 格式
    - 如图~\\ref{fig:}~所示
    - 如表~\\ref{tab:}~所示
    """
    issues = []

    # 检查缺少波浪号的引用格式
    patterns = [
        # 第\ref{chp:xxx}章 → 应为 第~\ref{chp:xxx}~章
        (re.compile(r'第\\ref\{'), "第~\\ref{{...}}~章 格式需要波浪号间距"),
        (re.compile(r'\\ref\{chp:[^}]*\}章'), "\\ref{{chp:...}}章 格式需要波浪号间距"),
        # 图\ref → 图~\ref
        (re.compile(r'图\\ref\{'), "图~\\ref{{...}} 格式需要波浪号间距"),
        (re.compile(r'\\ref\{fig:[^}]*\}所示'), "\\ref{{fig:...}}所示 格式需要波浪号间距"),
        # 表\ref → 表~\ref
        (re.compile(r'表\\ref\{'), "表~\\ref{{...}} 格式需要波浪号间距"),
        (re.compile(r'\\ref\{tab:[^}]*\}所示'), "\\ref{{tab:...}}所示 格式需要波浪号间距"),
        # 式\ref / 式\eqref → 式~\eqref
        (re.compile(r'式\\(?:eq)?ref\{'), "式~\\eqref{{...}} 格式需要波浪号间距"),
    ]

    for tex_file in tex_files:
        lines = read_file_lines(tex_file)
        rel_tex = os.path.relpath(tex_file, root)

        for lineno, line in enumerate(lines, 1):
            if is_comment_line(line):
                continue
            for pat, msg in patterns:
                if pat.search(line):
                    issues.append({
                        "severity": "Minor",
                        "file": rel_tex,
                        "line": lineno,
                        "message": msg,
                    })

    return {
        "check": "reference_format",
        "title": "交叉引用格式检查",
        "issues": issues,
    }


def gather_statistics(root, tex_files, verbose=False):
    """
    收集论文统计信息。
    """
    stats = {
        "chapter_count": 0,
        "total_lines": 0,
        "total_chars": 0,
        "equation_count": 0,
        "figure_count": 0,
        "table_count": 0,
        "citation_count": 0,
        "bib_entry_count": 0,
        "chapter_details": [],
        "estimated_pages": 0,
    }

    eq_envs = re.compile(r'\\begin\{(equation|align|align\*|gather|gather\*|multline)\}')
    fig_env = re.compile(r'\\begin\{figure\}|\\begin\{figure\*\}')
    tab_env = re.compile(r'\\begin\{table\}|\\begin\{table\*\}')
    chapter_cmd = re.compile(r'\\chapter\{')
    cite_pattern = re.compile(r'\\(?:cite|citen)\{([^}]+)\}')

    all_cited = set()

    for tex_file in tex_files:
        lines = read_file_lines(tex_file)
        rel_tex = os.path.relpath(tex_file, root)
        content = "".join(lines)
        line_count = len(lines)
        char_count = sum(len(l.strip()) for l in lines if not is_comment_line(l))

        stats["total_lines"] += line_count
        stats["total_chars"] += char_count

        chap_count = len(chapter_cmd.findall(content))
        eq_count = len(eq_envs.findall(content))
        fig_count = len(fig_env.findall(content))
        tab_count = len(tab_env.findall(content))

        stats["chapter_count"] += chap_count
        stats["equation_count"] += eq_count
        stats["figure_count"] += fig_count
        stats["table_count"] += tab_count

        # 收集 cite keys
        for m in cite_pattern.finditer(content):
            for key in m.group(1).split(","):
                key = key.strip()
                if key:
                    all_cited.add(key)

        stats["chapter_details"].append({
            "file": rel_tex,
            "lines": line_count,
            "chars": char_count,
            "equations": eq_count,
            "figures": fig_count,
            "tables": tab_count,
        })

    stats["citation_count"] = len(all_cited)

    # 解析 bib
    bib_file = os.path.join(root, "reference.bib")
    if os.path.isfile(bib_file):
        bib_content = "".join(read_file_lines(bib_file))
        stats["bib_entry_count"] = len(re.findall(r'@\w+\s*\{', bib_content))

    # 估算页数（约40行/页，仅非空非注释行）
    effective_lines = sum(
        1 for tf in tex_files
        for line in read_file_lines(tf)
        if line.strip() and not is_comment_line(line)
    )
    stats["estimated_pages"] = max(1, effective_lines // 40)

    return {
        "check": "statistics",
        "title": "论文统计信息",
        "stats": stats,
        "issues": [],
    }


# ============================================================
# 主流程
# ============================================================

def run_all_checks(root, verbose=False):
    """运行所有检查模块，返回结果列表"""
    tex_files = find_tex_files(root)

    if not tex_files:
        print(f"错误: 在 {root} 中未找到任何 .tex 文件", file=sys.stderr)
        sys.exit(1)

    checks = [
        check_figure_paths,
        check_cross_references,
        check_citations,
        check_unicode_math,
        check_subscript_superscript,
        check_table_format,
        check_reference_format,
        gather_statistics,
    ]

    results = []
    for check_func in checks:
        result = check_func(root, tex_files, verbose=verbose)
        results.append(result)

    return results


def print_text_report(results, verbose=False):
    """以彩色终端格式输出报告"""
    print(f"\n{Colors.BOLD}{'=' * 60}")
    print("  东南大学硕士论文 LaTeX 自动化检查报告")
    print(f"{'=' * 60}{Colors.RESET}\n")

    severity_counts = defaultdict(int)
    total_issues = 0

    for result in results:
        title = result.get("title", result["check"])
        check_issues = result.get("issues", [])

        # 统计信息单独处理
        if result["check"] == "statistics":
            stats = result["stats"]
            print(f"{Colors.BOLD}📊 {title}{Colors.RESET}")
            print(f"  章节数量: {stats['chapter_count']}")
            print(f"  估算页数: ~{stats['estimated_pages']} 页")
            print(f"  公式数量: {stats['equation_count']}")
            print(f"  图片数量: {stats['figure_count']}")
            print(f"  表格数量: {stats['table_count']}")
            print(f"  引用文献: {stats['citation_count']} / bib条目: {stats['bib_entry_count']}")
            if verbose:
                print(f"  总行数: {stats['total_lines']}")
                print(f"  各章节详情:")
                for ch in stats["chapter_details"]:
                    print(f"    {ch['file']}: {ch['lines']}行, "
                          f"{ch['equations']}公式, {ch['figures']}图, {ch['tables']}表")
            print()
            continue

        # 其他检查模块
        issue_count = len(check_issues)
        total_issues += issue_count

        if issue_count == 0:
            print(f"{Colors.GREEN}✅ {title}: 无问题{Colors.RESET}")
        else:
            print(f"{Colors.BOLD}📋 {title} ({issue_count} 个问题){Colors.RESET}")
            for issue in check_issues:
                sev = issue["severity"]
                severity_counts[sev] += 1
                color = SEVERITY_COLORS.get(sev, "")
                symbol = SEVERITY_SYMBOLS.get(sev, "")
                loc = f"{issue['file']}:{issue['line']}" if issue.get("line") else issue.get("file", "")
                print(f"  {symbol} {colored(f'[{sev}]', color)} {loc}")
                print(f"     {issue['message']}")
        print()

    # 总结
    print(f"{Colors.BOLD}{'=' * 60}")
    print(f"  检查总结")
    print(f"{'=' * 60}{Colors.RESET}")
    print(f"  总问题数: {total_issues}")
    for sev in ["Critical", "Major", "Minor", "Info"]:
        count = severity_counts.get(sev, 0)
        if count > 0:
            color = SEVERITY_COLORS[sev]
            symbol = SEVERITY_SYMBOLS[sev]
            print(f"  {symbol} {colored(sev, color)}: {count}")
    print()

    if severity_counts.get("Critical", 0) > 0:
        print(colored("  ⚠️  存在 Critical 级别问题，必须修复！", Colors.RED))
    elif total_issues == 0:
        print(colored("  🎉 恭喜！未发现任何问题。", Colors.GREEN))
    print()


def print_json_report(results):
    """以 JSON 格式输出报告"""
    # 汇总统计
    severity_counts = defaultdict(int)
    total_issues = 0
    for result in results:
        for issue in result.get("issues", []):
            severity_counts[issue["severity"]] += 1
            total_issues += 1

    output = {
        "summary": {
            "total_issues": total_issues,
            "by_severity": dict(severity_counts),
        },
        "checks": results,
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser(
        description="东南大学硕士论文LaTeX自动化检查工具"
    )
    parser.add_argument(
        "--root",
        default=".",
        help="论文根目录路径（默认: 当前目录）",
    )
    parser.add_argument(
        "--format",
        choices=["text", "json"],
        default="text",
        help="输出格式（默认: text）",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="显示详细信息",
    )

    args = parser.parse_args()

    root = os.path.abspath(args.root)
    if not os.path.isdir(root):
        print(f"错误: 目录不存在: {root}", file=sys.stderr)
        sys.exit(1)

    results = run_all_checks(root, verbose=args.verbose)

    if args.format == "json":
        print_json_report(results)
    else:
        print_text_report(results, verbose=args.verbose)


if __name__ == "__main__":
    main()
